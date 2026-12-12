from django.db import models

class Dataset(models.Model):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to="datasets/")
    rows = models.PositiveIntegerField(default=0)
    columns = models.PositiveIntegerField(default=0)
    column_names = models.JSONField(default=list)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Experiment(models.Model):
    TASK_CHOICES = [("classification", "Classification"), ("regression", "Regression")]
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name="experiments")
    target_column = models.CharField(max_length=255)
    algorithm = models.CharField(max_length=100)
    task = models.CharField(max_length=30, choices=TASK_CHOICES)
    metrics = models.JSONField(default=dict)
    details = models.JSONField(default=dict, blank=True)  # framework, loss history, hyper-parameters
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.algorithm} - {self.dataset.name}"
