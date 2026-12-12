from rest_framework import serializers
from .models import Dataset, Experiment

class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = ["id", "name", "rows", "columns", "column_names", "uploaded_at"]

class ExperimentSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)
    class Meta:
        model = Experiment
        fields = ["id", "dataset", "dataset_name", "target_column", "algorithm", "task", "metrics", "details", "created_at"]
