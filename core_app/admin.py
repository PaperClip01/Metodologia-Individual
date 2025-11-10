from django.contrib import admin
from core_app.models import SurveyResponse

@admin.register(SurveyResponse)
class SurveyResponseAdmin(admin.ModelAdmin):
    list_display = ('user', 'survey', 'question', 'selected_answer', 'creation_date')
    list_filter = ('user', 'survey', 'creation_date')
    search_fields = ('survey__name', 'question__text', 'selected_answer__text')

