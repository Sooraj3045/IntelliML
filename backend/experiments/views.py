from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
import pandas as pd
from .models import Dataset, Experiment
from .serializers import DatasetSerializer, ExperimentSerializer
from ml_engine.trainer import list_algorithms, train_model

@api_view(["GET"])
def health(request):
    return Response({"status": "ok", "service": "IntelliML API"})

@api_view(["GET", "POST"])
@parser_classes([MultiPartParser, FormParser])
def datasets(request):
    if request.method == "GET":
        return Response(DatasetSerializer(Dataset.objects.order_by("-uploaded_at"), many=True).data)
    uploaded = request.FILES.get("file")
    if not uploaded:
        return Response({"error": "Choose a CSV file."}, status=400)
    if not uploaded.name.lower().endswith(".csv"):
        return Response({"error": "Only CSV files are supported."}, status=400)
    if uploaded.size > 10 * 1024 * 1024:
        return Response({"error": "Maximum file size is 10 MB."}, status=400)
    dataset = Dataset.objects.create(name=uploaded.name, file=uploaded)
    try:
        frame = pd.read_csv(dataset.file.path)
        if frame.empty or len(frame.columns) < 2:
            raise ValueError("CSV needs data rows and at least two columns.")
        dataset.rows, dataset.columns = int(frame.shape[0]), int(frame.shape[1])
        dataset.column_names = frame.columns.astype(str).tolist()
        dataset.save()
    except Exception as exc:
        dataset.delete()
        return Response({"error": f"Could not read CSV: {exc}"}, status=400)
    return Response(DatasetSerializer(dataset).data, status=status.HTTP_201_CREATED)

@api_view(["GET"])
def dataset_preview(request, dataset_id):
    try:
        dataset = Dataset.objects.get(pk=dataset_id)
        frame = pd.read_csv(dataset.file.path).head(8).fillna("")
        return Response({"columns": frame.columns.tolist(), "rows": frame.to_dict(orient="records")})
    except Dataset.DoesNotExist:
        return Response({"error": "Dataset not found."}, status=404)
    except Exception as exc:
        return Response({"error": str(exc)}, status=400)

@api_view(["GET"])
def algorithms(request):
    return Response(list_algorithms())

@api_view(["GET", "POST"])
def experiments(request):
    if request.method == "GET":
        rows = Experiment.objects.select_related("dataset").order_by("-created_at")
        return Response(ExperimentSerializer(rows, many=True).data)
    try:
        dataset = Dataset.objects.get(pk=request.data.get("dataset"))
        target, task, algorithm = request.data.get("target_column"), request.data.get("task"), request.data.get("algorithm")
        metrics, details = train_model(dataset.file.path, target, task, algorithm)
        experiment = Experiment.objects.create(
            dataset=dataset, target_column=target, task=task, algorithm=algorithm, metrics=metrics, details=details
        )
        return Response(ExperimentSerializer(experiment).data, status=status.HTTP_201_CREATED)
    except Dataset.DoesNotExist:
        return Response({"error": "Dataset not found."}, status=404)
    except Exception as exc:
        return Response({"error": str(exc)}, status=400)
