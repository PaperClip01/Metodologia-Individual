from django.http import JsonResponse
from django.db.models import Q, Count
from django.urls import reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth import authenticate, login, update_session_auth_hash
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.csrf import csrf_exempt
from accounts_app.forms import CustomUserCreationForm
from accounts_app.models import CustomUser
from core_app.models import Gallery, Archetype, Survey, Question, Answer, SurveyResponse
from datetime import datetime
from collections import defaultdict
import random
import json

def landing_page(request):
    return render(request, 'core_app/landing_page.html')

def us(request):
    return render(request, 'core_app/us.html')

def terms_and_conditions(request):
    return render(request, 'core_app/terms_and_conditions.html')

def signin(request):
    error_message = None
    blocked_message = None

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            error_message = "Correo electrónico no registrado."
            user = None

        if user:
            if user.is_blocked:
                blocked_message = "La cuenta está bloqueada. Para desbloquearla, contáctenos a través de wave@gmail.com."
            else:
                auth_user = authenticate(request, username=user.username, password=password)
                if auth_user:
                    login(request, auth_user)
                    request.session['login_attempts'] = 0

                    # Verificación por grupo
                    if user.groups.filter(name='admin').exists():
                        return redirect('home_admin')
                    elif user.groups.filter(name='user_person').exists():
                        return redirect('home_user_person')
                    else:
                        return redirect('landing_page')  # Fallback si no tiene grupo
                else:
                    attempts = request.session.get('login_attempts', 0) + 1
                    request.session['login_attempts'] = attempts
                    if attempts >= 3:
                        user.is_blocked = True
                        user.save()
                        blocked_message = "La cuenta está bloqueada. Para desbloquearla, contáctenos a través de wave@gmail.com."
                    else:
                        error_message = f"Contraseña incorrecta. Intento {attempts} de 3."

    return render(request, 'core_app/signin.html', {
        'error_message': error_message,
        'blocked_message': blocked_message
    })

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()

            # Crear grupos si no existen
            user_group, _ = Group.objects.get_or_create(name='user_person')
            admin_group, _ = Group.objects.get_or_create(name='admin')

            # Asignar grupo user_person por defecto
            user.groups.add(user_group)

            login(request, user)
            return redirect('home_user_person')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'core_app/signup.html', {'form': form})

@login_required
def signout(request):
    from django.contrib.auth import logout
    logout(request)
    return render(request, 'core_app/signout.html')

@login_required
def user_profile(request):
    user = request.user

    # Galerías con arquetipos desbloqueados por el usuario
    galleries = Gallery.objects.prefetch_related('archetypes').filter(
        archetypes__in=Archetype.objects.filter(unlocked_by=user)
    ).distinct()

    # Marcar arquetipos desbloqueados por el usuario
    for gallery in galleries:
        for archetype in gallery.archetypes.all():
            archetype.unlocked_by_user = archetype.unlocked_by.filter(id=user.id).exists()

    return render(request, 'core_app/user_profile.html', {
        'galleries': galleries,
    }
    )

@login_required
def change_email(request):
    error_message = None

    if request.method == 'POST':
        new_email = request.POST.get('new_email')
        password = request.POST.get('password')

        # Validar contraseña
        if not request.user.check_password(password):
            error_message = "La contraseña es incorrecta."
        # Validar email duplicado
        elif CustomUser.objects.filter(email=new_email).exclude(pk=request.user.pk).exists():
            error_message = "Ese correo ya está en uso."
        # Validar dominio
        elif not (new_email.endswith("@gmail.com") or new_email.endswith("@outlook.com")):
            error_message = "Solo se permiten correos @gmail.com o @outlook.com."
        else:
            request.user.email = new_email
            request.user.save()
            update_session_auth_hash(request, request.user)
            return redirect('user_profile')

    return render(request, 'core_app/change_email.html', {'error_message': error_message})

@login_required
def change_password(request):
    error_message = None

    if request.method == 'POST':
        current = request.POST.get('current_password')
        new = request.POST.get('new_password')
        confirm = request.POST.get('confirm_password')

        # Validaciones
        if not current or not request.user.check_password(current):
            error_message = "La contraseña actual es incorrecta."
        elif not new or not confirm:
            error_message = "La nueva contraseña y su confirmación no pueden estar vacías."
        elif new != confirm:
            error_message = "Las contraseñas no coinciden."
        elif len(new) < 8:
            error_message = "La nueva contraseña debe tener al menos 8 caracteres."
        else:
            request.user.set_password(new)
            request.user.save()
            update_session_auth_hash(request, request.user)
            return redirect('user_profile')

    return render(request, 'core_app/change_password.html', {'error_message': error_message})

@login_required
def change_profilepicture(request):
    error_message = None

    if request.method == 'POST':
        image = request.FILES.get('profile_picture')
        if image:
            request.user.profile_picture = image
            request.user.save()
            return redirect('user_profile')
        else:
            error_message = "No se seleccionó ninguna imagen."

    return render(request, 'core_app/change_profilepicture.html', {'error_message': error_message})

@login_required
def home_user_person(request):
    return render(request, 'core_app/home_user_person.html')

@login_required
def home_admin(request):
    return render(request, 'core_app/home_admin.html')

def is_admin(user):
    return user.groups.filter(name='admin').exists()
    
@login_required
def view_galleries(request):
    query = request.GET.get('query', '').strip()
    current_gallery = Gallery.objects.filter(current=True).first()

    if query:
        galleries = Gallery.objects.filter(name__icontains=query)
        archetypes = Archetype.objects.filter(name__icontains=query)

        # Marcar si cada galería está en uso
        for gallery in galleries:
            gallery.in_use = Survey.objects.filter(gallery_used=gallery).exists()

        return render(request, 'core_app/view_galleries.html', {
            'query': query,
            'galleries': galleries,
            'archetypes': archetypes,
            'current_gallery': current_gallery
        })

    galleries = Gallery.objects.all().order_by('-creation_date')
    paginator = Paginator(galleries, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Marcar si cada galería está en uso
    for gallery in page_obj:
        gallery.in_use = Survey.objects.filter(gallery_used=gallery).exists()

    return render(request, 'core_app/view_galleries.html', {
        'page_obj': page_obj,
        'current_gallery': current_gallery
    })

@login_required
def add_gallery(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        picture = request.FILES.get('picture')

        if not name:
            return render(request, 'core_app/add_gallery.html', {
                'error': 'El nombre es obligatorio.'
            })

        gallery = Gallery.objects.create(
            name=name,
            description=description,
            id_creator=request.user,
            picture=picture if picture else None,
            current=False
        )

        return redirect('view_gallery', gallery.id)

    return render(request, 'core_app/add_gallery.html')

@login_required
def view_gallery(request, id):
    gallery = get_object_or_404(Gallery, id=id)
    
    # Arquetipos ordenados por valor descendente
    archetypes = Archetype.objects.filter(gallery=gallery).order_by('-value')

    context = {
        'gallery': gallery,
        'archetypes': archetypes,
        'archetype_count': archetypes.count(),  # opcional si querés usarlo como variable separada
    }

    return render(request, 'core_app/view_gallery.html', context)

@login_required
def delete_gallery(request, gallery_id):
    gallery = get_object_or_404(Gallery, id=gallery_id)

    # Verificar si está asignada a alguna encuesta
    if Survey.objects.filter(gallery_used=gallery).exists():
        return redirect('view_galleries')

    gallery.delete()
    return redirect('view_galleries')

@login_required
def view_galleries(request):
    query = request.GET.get('query', '').strip()

    # Galerías con contador de arquetipos
    galleries = Gallery.objects.annotate(archetype_count=Count('archetypes'))

    # Galería actual solo si tiene 21 arquetipos
    current_gallery = galleries.filter(current=True, archetype_count=21).first()

    # Filtro de búsqueda
    if query:
        galleries = galleries.filter(name__icontains=query)
        archetypes = Archetype.objects.filter(name__icontains=query)
    else:
        archetypes = None

    # Paginación
    paginator = Paginator(galleries.order_by('-creation_date'), 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'query': query,
        'galleries': galleries if query else None,
        'archetypes': archetypes,
        'page_obj': page_obj,
        'current_gallery': current_gallery,
    }

    return render(request, 'core_app/view_galleries.html', context)

@login_required
def set_current_gallery(request, gallery_id):
    if request.method == 'POST':
        # Obtener la galería con conteo de arquetipos
        gallery = get_object_or_404(
            Gallery.objects.annotate(archetype_count=Count('archetypes')),
            id=gallery_id
        )

        # Validar que tenga exactamente 21 arquetipos
        if gallery.archetype_count != 21:
            # Redirigir sin modificar nada
            return redirect('view_gallery', id=gallery.id)

        # Desactivar la actual
        Gallery.objects.filter(current=True).update(current=False)

        # Activar la nueva
        gallery.current = True
        gallery.save()

    return redirect('view_galleries')

@login_required
def modify_gallery(request, id):
    gallery = get_object_or_404(Gallery, id=id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        picture = request.FILES.get('picture')

        if not name:
            return render(request, 'core_app/modify_gallery.html', {
                'gallery': gallery,
                'error': 'El nombre es obligatorio.'
            })

        gallery.name = name
        gallery.description = description
        if picture:
            gallery.picture = picture
        gallery.save()

        return redirect('view_gallery', gallery.id)

    return render(request, 'core_app/modify_gallery.html', {
        'gallery': gallery
    })

@login_required
def add_archetype(request, id):
    gallery = get_object_or_404(Gallery, id=id)
    value_range = list(range(-10, 11))
    taken_values = gallery.archetypes.values_list('value', flat=True)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        value = request.POST.get('value')
        description = request.POST.get('description', '').strip()
        picture = request.FILES.get('picture')

        context = {
            'gallery': gallery,
            'value_range': value_range,
            'taken_values': taken_values,
            'name': name,
            'description': description,
            'selected_value': value,
        }

        if not name or value is None or not picture:
            context['error'] = 'El nombre, el valor y la imagen son obligatorios.'
            return render(request, 'core_app/add_archetype.html', context)

        try:
            value = int(value)
        except ValueError:
            context['error'] = 'El valor debe ser un número entero.'
            return render(request, 'core_app/add_archetype.html', context)

        if value < -10 or value > 10:
            context['error'] = 'El valor debe estar entre -10 y +10.'
            return render(request, 'core_app/add_archetype.html', context)

        if gallery.archetypes.filter(value=value).exists():
            context['error'] = f'Ya existe un arquetipo con el valor {value} en esta galería.'
            return render(request, 'core_app/add_archetype.html', context)

        Archetype.objects.create(
            id_creator=request.user,
            name=name,
            value=value,
            description=description,
            picture=picture,
            gallery=gallery
        )
        return redirect('view_gallery', id=gallery.id)

    return render(request, 'core_app/add_archetype.html', {
        'gallery': gallery,
        'value_range': value_range,
        'taken_values': taken_values,
        'name': '',
        'description': '',
        'selected_value': '',
    })

@login_required
def modify_archetype(request, id):
    archetype = get_object_or_404(Archetype, id=id)
    gallery = archetype.gallery
    value_range = list(range(-10, 11))
    taken_values = gallery.archetypes.exclude(id=archetype.id).values_list('value', flat=True)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        value = request.POST.get('value')
        description = request.POST.get('description', '').strip()
        picture = request.FILES.get('picture')  # opcional en edición

        context = {
            'archetype': archetype,
            'gallery': gallery,
            'value_range': value_range,
            'taken_values': taken_values,
            'name': name,
            'description': description,
            'selected_value': value,
        }

        if not name or value is None:
            context['error'] = 'El nombre y el valor son obligatorios.'
            return render(request, 'core_app/modify_archetype.html', context)

        try:
            value = int(value)
        except ValueError:
            context['error'] = 'El valor debe ser un número entero.'
            return render(request, 'core_app/modify_archetype.html', context)

        if value < -10 or value > 10:
            context['error'] = 'El valor debe estar entre -10 y +10.'
            return render(request, 'core_app/modify_archetype.html', context)

        if gallery.archetypes.exclude(id=archetype.id).filter(value=value).exists():
            context['error'] = f'Ya existe otro arquetipo con el valor {value} en esta galería.'
            return render(request, 'core_app/modify_archetype.html', context)

        # Actualizar campos
        archetype.name = name
        archetype.value = value
        archetype.description = description
        if picture:
            archetype.picture = picture
        archetype.save()

        return redirect('view_gallery', id=gallery.id)

    # GET: precargar datos
    return render(request, 'core_app/modify_archetype.html', {
        'archetype': archetype,
        'gallery': gallery,
        'value_range': value_range,
        'taken_values': taken_values,
        'name': archetype.name,
        'description': archetype.description,
        'selected_value': archetype.value,
    })

@login_required
def delete_archetype(request, id):
    archetype = get_object_or_404(Archetype, id=id)
    gallery_id = archetype.gallery.id

    if request.method == 'POST':
        archetype.delete()
        return redirect('view_gallery', id=gallery_id)

    return render(request, 'core_app/confirm_delete_archetype.html', {'archetype': archetype})

@login_required
def view_surveys(request):
    query = request.GET.get('query', '').strip()
    surveys = Survey.objects.filter(id_creator=request.user)

    if query:
        surveys = surveys.filter(name__icontains=query)

    return render(request, 'core_app/view_surveys.html', {
        'surveys': surveys,
        'query': query
    })

@login_required
def view_survey(request, id):
    survey = get_object_or_404(Survey, id=id, id_creator=request.user)

    # Anotar cuántas respuestas tiene cada pregunta
    questions = survey.questions.annotate(answer_count=Count('answers'))

    # Verificar si la encuesta es tomable
    has_min_questions = questions.count() >= 7
    all_questions_have_answers = all(q.answer_count > 0 for q in questions)
    can_take_survey = has_min_questions and all_questions_have_answers

    return render(request, 'core_app/view_survey.html', {
        'survey': survey,
        'questions': questions,
        'can_take_survey': can_take_survey,
    })

@login_required
def add_question(request, survey_id):
    survey = get_object_or_404(Survey, id=survey_id, id_creator=request.user)
    if survey.questions.count() >= 21:
        return redirect(f'/surveys/{survey.id}/?max_questions=1')

    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if not text:
            return redirect(f'/surveys/{survey.id}/?error_question=1')

        Question.objects.create(survey=survey, text=text, id_creator=request.user)
        return redirect('view_survey', id=survey.id)

    return redirect('view_survey', id=survey.id)

@login_required
def add_answer(request, question_id):
    question = get_object_or_404(Question, id=question_id, id_creator=request.user)

    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        points = request.POST.get('points')

        if not text or points is None:
            return redirect(f'/surveys/{question.survey.id}/?error_answer=1#question-{question.id}')

        try:
            points = int(points)
        except ValueError:
            return redirect(f'/surveys/{question.survey.id}/?error_answer=1#question-{question.id}')

        Answer.objects.create(
            question=question,
            text=text,
            points=points,
            id_creator=request.user
        )

        url = reverse('view_survey', args=[question.survey.id])
        return redirect(f"{url}#question-{question.id}")

    return redirect('view_survey', id=question.survey.id)

@login_required
def add_survey(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if not name:
            return render(request, 'core_app/add_survey.html', {
                'error': 'El nombre es obligatorio.'
            })

        Survey.objects.create(
            name=name,
            description=description,
            id_creator=request.user,
            id_surveyed=request.user  # o el usuario objetivo si aplica
        )
        return redirect('view_surveys')

    return render(request, 'core_app/add_survey.html')

@login_required
def delete_survey(request, id):
    survey = get_object_or_404(Survey, id=id, id_creator=request.user)
    if request.method == 'POST':
        survey.delete()
    return redirect('view_surveys')

@login_required
def modify_question(request, id):
    question = get_object_or_404(Question, id=id, id_creator=request.user)
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if not text:
            return render(request, 'core_app/modify_question.html', {
                'question': question,
                'error': 'El texto no puede estar vacío.'
            })
        question.text = text
        question.save()
        return redirect('view_survey', id=question.survey.id)

    return render(request, 'core_app/modify_question.html', {
        'question': question
    })

@login_required
def delete_question(request, id):
    question = get_object_or_404(Question, id=id, id_creator=request.user)
    survey_id = question.survey.id
    if request.method == 'POST':
        question.delete()
    return redirect('view_survey', id=survey_id)

@login_required
def modify_answer(request, id):
    answer = get_object_or_404(Answer, id=id, id_creator=request.user)
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        points = request.POST.get('points')

        if not text or points is None:
            return render(request, 'core_app/modify_answer.html', {
                'answer': answer,
                'error': 'Todos los campos son obligatorios.'
            })

        try:
            points = int(points)
        except ValueError:
            return render(request, 'core_app/modify_answer.html', {
                'answer': answer,
                'error': 'Los puntos deben ser un número válido.'
            })

        answer.text = text
        answer.points = points
        answer.save()
        return redirect('view_survey', id=answer.question.survey.id)

    return render(request, 'core_app/modify_answer.html', {
        'answer': answer
    })

@login_required
def delete_answer(request, id):
    answer = get_object_or_404(Answer, id=id, id_creator=request.user)
    survey_id = answer.question.survey.id
    if request.method == 'POST':
        answer.delete()
    return redirect('view_survey', id=survey_id)

@login_required
def take_survey(request, id):
    survey = get_object_or_404(Survey, id=id)

    # GET: seleccionar 7 preguntas aleatorias y guardarlas en sesión
    if request.method == 'GET':
        all_questions = list(survey.questions.all())
        if len(all_questions) < 7:
            return redirect('view_survey', id=survey.id)

        selected_questions = random.sample(all_questions, 7)
        request.session['selected_question_ids'] = [q.id for q in selected_questions]

        return render(request, 'core_app/take_survey.html', {
            'survey': survey,
            'questions': selected_questions
        })

    # POST: recuperar las mismas preguntas desde sesión
    question_ids = request.session.get('selected_question_ids')
    if not question_ids:
        return redirect('take_survey', id=survey.id)

    selected_questions = Question.objects.filter(id__in=question_ids)
    total_points = 0

    for q in selected_questions:
        answer_id = request.POST.get(f'question_{q.id}')
        if not answer_id:
            return render(request, 'core_app/take_survey.html', {
                'survey': survey,
                'questions': selected_questions,
                'error': 'Todas las preguntas deben ser respondidas.'
            })
        answer = get_object_or_404(Answer, id=answer_id, question=q)
        SurveyResponse.objects.create(
            survey=survey,
            survey_name=survey.name,
            survey_description=survey.description,
            question=q,
            selected_answer=answer,
            user=request.user
        )

        total_points += answer.points

    survey.total_points = total_points

    gallery = survey.gallery_used
    if gallery:
        archetype = gallery.archetypes.filter(value=total_points).first()
        if archetype:
            survey.archetype_unlocked = archetype

    survey.save()

    if 'selected_question_ids' in request.session:
        del request.session['selected_question_ids']

    return redirect('view_result', id=survey.id)

@login_required
def submit_survey(request, id):
    survey = get_object_or_404(Survey, id=id)

    # Recuperar las 7 preguntas seleccionadas desde sesión
    question_ids = request.session.get('selected_question_ids')
    if not question_ids:
        return redirect('take_survey', id=survey.id)

    selected_questions = Question.objects.filter(id__in=question_ids)
    total_points = 0
    selected_answers = []

    for question in selected_questions:
        answer_id = request.POST.get(f'question_{question.id}')
        if not answer_id:
            return redirect(f"{request.path}?error=missing_answer")

        answer = get_object_or_404(Answer, id=answer_id, question=question)
        total_points += answer.points
        selected_answers.append((question, answer))

    # Guardar respuestas
    for question, answer in selected_answers:
        SurveyResponse.objects.create(
            survey=survey,
            survey_name=survey.name,
            survey_description=survey.description,
            question=question,
            selected_answer=answer,
            user=request.user
        )

    survey.total_points = total_points

    # Usar la galería marcada como current
    gallery = survey.gallery_used

    # Buscar arquetipo por valor exacto o extremo más cercano
    archetype = None
    if gallery:
        archetypes = gallery.archetypes.all()
        values = [a.value for a in archetypes]
        min_value = min(values)
        max_value = max(values)

        # Ajustar el puntaje si está fuera de rango
        adjusted_value = max(min(total_points, max_value), min_value)

        # Buscar arquetipo con ese valor
        archetype = archetypes.filter(value=adjusted_value).first()
        if archetype:
            survey.archetype_unlocked = archetype
            archetype.unlocked_by.add(request.user)

    survey.save()
    request.session.pop('selected_question_ids', None)

    return redirect('view_result', id=survey.id)

@login_required
def view_result(request, id):
    survey = get_object_or_404(Survey, id=id)

    # Validación: solo mostrar si la survey tiene arquetipo desbloqueado
    if not survey.archetype_unlocked or not survey.gallery_used:
        return render(request, 'core_app/view_result.html', {
            'survey': survey,
            'error': 'Esta encuesta no ha desbloqueado ningún arquetipo aún.'
        })

    return render(request, 'core_app/view_result.html', {
        'survey': survey,
        'gallery': survey.gallery_used,
        'archetype': survey.archetype_unlocked
    })

@login_required
def view_user_archetypes(request, id):
    gallery = get_object_or_404(Gallery, id=id)
    archetypes = gallery.archetypes.filter(unlocked_by=request.user)
    return render(request, 'core_app/view_user_archetypes.html', {
        'gallery': gallery,
        'archetypes': archetypes
    })

@login_required
def view_archetype(request, id):
    archetype = get_object_or_404(Archetype, id=id)
    gallery = archetype.gallery
    return render(request, 'core_app/view_archetype.html', {
        'archetype': archetype,
        'gallery': gallery
    })

@login_required
def view_surveyresponses(request):
    query = request.GET.get('q', '')
    user_filter = request.GET.get('user')
    survey_filter = request.GET.get('survey')
    date_filter = request.GET.get('date')

    responses = SurveyResponse.objects.select_related('user', 'survey', 'question', 'selected_answer')

    # Búsqueda textual
    if query:
        responses = responses.filter(
            Q(survey__name__icontains=query) |
            Q(question__text__icontains=query) |
            Q(selected_answer__text__icontains=query)
        )

    # Filtros
    if user_filter:
        responses = responses.filter(user__id=user_filter)
    if survey_filter:
        responses = responses.filter(survey__id=survey_filter)
    if date_filter:
        try:
            date_obj = datetime.strptime(date_filter, '%Y-%m-%d')
            responses = responses.filter(creation_date__date=date_obj.date())
        except ValueError:
            pass

    responses = responses.order_by('-creation_date')
    paginator = Paginator(responses, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    users = CustomUser.objects.filter(responses_given__isnull=False).distinct()
    surveys = Survey.objects.filter(responses__isnull=False).distinct()

    return render(request, 'core_app/view_surveyresponses.html', {
        'page_obj': page_obj,
        'query': query,
        'user_filter': user_filter,
        'survey_filter': survey_filter,
        'date_filter': date_filter,
        'users': users,
        'surveys': surveys,
    })

@login_required
def select_survey(request):
    query = request.GET.get('query', '')

    # Encuestas con al menos 7 preguntas, y cada pregunta con al menos una respuesta
    surveys = Survey.objects.annotate(
        question_count=Count('questions'),
        valid_questions=Count('questions', filter=Q(questions__answers__isnull=False))
    ).filter(question_count__gte=7, valid_questions__gte=7)

    if query:
        surveys = surveys.filter(name__icontains=query)

    return render(request, 'core_app/select_survey.html', {
        'surveys': surveys,
        'query': query,
    })

@login_required
def modify_survey(request, survey_id):
    survey = get_object_or_404(Survey, id=survey_id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if not name:
            return render(request, 'core_app/modify_survey.html', {
                'survey': survey,
                'error': 'El nombre no puede estar vacío.'
            })

        survey.name = name
        survey.description = description
        survey.save()
        return redirect('view_surveys')

    return render(request, 'core_app/modify_survey.html', {
        'survey': survey
    })

@login_required
def assign_gallery(request, survey_id):
    survey = get_object_or_404(Survey, id=survey_id)
    query = request.GET.get('query', '').strip()
    galleries = Gallery.objects.all()

    if query:
        galleries = galleries.filter(name__icontains=query)

    if request.method == 'POST':
        gallery_id = request.POST.get('gallery_id')
        if gallery_id:
            selected_gallery = get_object_or_404(Gallery, id=gallery_id)

            if selected_gallery.archetypes.count() < 21:
                messages.error(request, "Esta galería no puede ser asignada porque no tiene sus 21 arquetipos.")
            else:
                survey.gallery_used = selected_gallery
                survey.save()

        return redirect('assign_gallery', survey_id=survey.id)

    return render(request, 'core_app/assign_gallery.html', {
        'survey': survey,
        'galleries': galleries,
        'query': query
    })



























