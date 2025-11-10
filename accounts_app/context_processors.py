def user_group_context(request):
    is_admin = False
    is_user_person = False

    if request.user.is_authenticated:
        is_admin = request.user.groups.filter(name='admin').exists()
        is_user_person = request.user.groups.filter(name='user_person').exists()

    return {
        'is_admin': is_admin,
        'is_user_person': is_user_person,
    }