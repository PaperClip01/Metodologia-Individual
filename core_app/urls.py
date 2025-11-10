from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('us/', views.us, name='us'),
    path('terms/', views.terms_and_conditions, name='terms_and_conditions'),
    path('signin/', views.signin, name='signin'),
    path('signup/', views.signup, name='signup'),
    path('signout/', views.signout, name='signout'),

    path('home_admin/', views.home_admin, name='home_admin'),
    path('home_admin/galleries/', views.view_galleries, name='view_galleries'),
    path('home_admin/galleries/add/', views.add_gallery, name='add_gallery'),
    path('home_admin/galleries/<int:id>/', views.view_gallery, name='view_gallery'),
    path('home_admin/galleries/<int:id>/delete/', views.delete_gallery, name='delete_gallery'),
    path('home_admin/galleries/<int:id>/modify/', views.modify_gallery, name='modify_gallery'),
    path('home_admin/galleries/<int:id>/archetypes/add/', views.add_archetype, name='add_archetype'),
    path('set_current_gallery/<int:gallery_id>/', views.set_current_gallery, name='set_current_gallery'),
    path('home_admin/archetypes/<int:id>/modify/', views.modify_archetype, name='modify_archetype'),
    path('home_admin/archetypes/<int:id>/delete/', views.delete_archetype, name='delete_archetype'),

    
    path('home_admin/surveys/', views.view_surveys, name='view_surveys'),
    path('surveys/', views.view_surveys, name='view_surveys'),
    path('surveys/<int:id>/', views.view_survey, name='view_survey'),
    path('surveys/<int:id>/take/', views.take_survey, name='take_survey'),
    path('surveys/<int:survey_id>/add-question/', views.add_question, name='add_question'),
    path('questions/<int:question_id>/add-answer/', views.add_answer, name='add_answer'),
    path('surveys/add/', views.add_survey, name='add_survey'),
    path('surveys/<int:id>/delete/', views.delete_survey, name='delete_survey'),
    path('surveys/<int:id>/take/', views.take_survey, name='take_survey'),
    path('surveys/<int:id>/submit/', views.submit_survey, name='submit_survey'),
    path('surveys/<int:id>/result/', views.view_result, name='view_result'),
    path('questions/<int:id>/modify/', views.modify_question, name='modify_question'),
    path('questions/<int:id>/delete/', views.delete_question, name='delete_question'),

    path('galleries/<int:gallery_id>/delete/', views.delete_gallery, name='delete_gallery'),
    path('answers/<int:id>/modify/', views.modify_answer, name='modify_answer'),
    path('answers/<int:id>/delete/', views.delete_answer, name='delete_answer'),

    path('home_user_person/', views.home_user_person, name='home_user_person'),
    
    path('user/archetypes/<int:id>/', views.view_user_archetypes, name='view_user_archetypes'),
    path('archetype/<int:id>/', views.view_archetype, name='view_archetype'),

    path('respuestas/', views.view_surveyresponses, name='view_surveyresponses'),

    path('seleccionar-encuesta/', views.select_survey, name='select_survey'),
    path('surveys/<int:survey_id>/modify/', views.modify_survey, name='modify_survey'),
    path('surveys/<int:survey_id>/assign-gallery/', views.assign_gallery, name='assign_gallery'),


    path('profile/', views.user_profile, name='user_profile'),
    path('change-email/', views.change_email, name='change_email'),
    path('change-profilepicture/', views.change_profilepicture, name='change_profilepicture'),
    path('change-password/', views.change_password, name='change_password'),
]
