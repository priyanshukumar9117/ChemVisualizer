import pandas as pd
from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import Dataset, Equipment
from .serializers import DatasetSerializer, EquipmentSerializer
from django.db import transaction

class DatasetViewSet(viewsets.ModelViewSet):
    queryset = Dataset.objects.all().order_by('-uploaded_at')
    serializer_class = DatasetSerializer

    def create(self, request, *args, **kwargs):
        file = request.FILES.get('file')
        if not file:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)

        # Validate file type
        if not file.name.endswith('.csv'):
            return Response({"error": "File must be a CSV"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Parse CSV
            df = pd.read_csv(file)
            required_cols = ['Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']
            
            # Check columns (case insensitive matching?)
            # Let's try to match exactly as per requirements first, or clean up if needed.
            # Assuming headers match requirement: Name, Type, Flowrate, Pressure, Temperature
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                 return Response({"error": f"Missing columns: {missing_cols}"}, status=status.HTTP_400_BAD_REQUEST)

            with transaction.atomic():
                # Create Dataset
                dataset = Dataset.objects.create(file=file)
                
                # Bulk create equipment
                equipments = []
                for _, row in df.iterrows():
                    equipments.append(Equipment(
                        dataset=dataset,
                        name=row['Name'],
                        type=row['Type'],
                        flowrate=row['Flowrate'],
                        pressure=row['Pressure'],
                        temperature=row['Temperature']
                    ))
                Equipment.objects.bulk_create(equipments)

            # Return serializer data
            serializer = self.get_serializer(dataset)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def retrieve(self, request, *args, **kwargs):
        # Override retrieve to optionally provide summary stats
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        data = serializer.data
        
        # Add summary stats
        equipments = instance.equipments.all()
        if equipments.exists():
            df = pd.DataFrame(list(equipments.values('flowrate', 'pressure', 'temperature', 'type')))
            summary = {
                'avg_flowrate': df['flowrate'].mean(),
                'avg_pressure': df['pressure'].mean(),
                'avg_temperature': df['temperature'].mean(),
                'count_by_type': df['type'].value_counts().to_dict()
            }
            data['summary'] = summary
            
        return Response(data)
