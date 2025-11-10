from django.db import models
from django.conf import settings

# Clases Abstractas
class VisualEntityComplex(models.Model):
    id_creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    creation_date = models.DateTimeField(auto_now_add=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    picture = models.ImageField(upload_to='visual_entities/', blank=True, null=True)

    class Meta:
        abstract = True

class VisualEntitySimple(models.Model):
    id_creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    creation_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True

# Hereda de VisualEntityComplex

class Gallery(VisualEntityComplex):
    current = models.BooleanField(default=False)

    def __str__(self):
        return f"Gallery: {self.name}"

class Archetype(VisualEntityComplex):
    value = models.IntegerField()
    gallery = models.ForeignKey('Gallery', on_delete=models.CASCADE, related_name='archetypes')
    unlocked_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='unlocked_archetypes', blank=True)

    def __str__(self):
        return f"Archetype: {self.name} ({self.value})"

# Hereda de VisualEntitySimple

class Survey(VisualEntitySimple):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    id_surveyed = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='surveys_taken')
    gallery_used = models.ForeignKey('Gallery', on_delete=models.SET_NULL, null=True, blank=True)
    archetype_unlocked = models.ForeignKey('Archetype', on_delete=models.SET_NULL, null=True, blank=True)
    total_points = models.IntegerField(default=0)

    def __str__(self):
        return f"Survey: {self.name} ({self.id_surveyed.username})"

class Question(VisualEntitySimple):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()

    def __str__(self):
        return f"Question: {self.text[:50]}..."

class Answer(VisualEntitySimple):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    text = models.CharField(max_length=255)
    points = models.IntegerField()

    def __str__(self):
        return f"Answer: {self.text} ({self.points} pts)"
    
# Clases Independienes

class SurveyResponse(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.SET_NULL, null=True, blank=True, related_name='responses')
    survey_name = models.CharField(max_length=100, blank=True)
    survey_description = models.TextField(blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='responses_given')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_answer = models.ForeignKey(Answer, on_delete=models.CASCADE)
    creation_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Response to Q{self.question.id} by {self.user.username}"
