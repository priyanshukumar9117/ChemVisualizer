from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

class Dataset(models.Model):
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file = models.FileField(upload_to='datasets/')
    # You might want to store summary stats here to avoid re-calc
    
    def __str__(self):
        return f"Dataset {self.id} - {self.uploaded_at}"

class Equipment(models.Model):
    dataset = models.ForeignKey(Dataset, related_name='equipments', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=100)
    flowrate = models.FloatField()
    pressure = models.FloatField()
    temperature = models.FloatField()

    def __str__(self):
        return f"{self.name} ({self.type})"

@receiver(post_save, sender=Dataset)
def delete_old_datasets(sender, instance, **kwargs):
    # Keep only the last 5 datasets
    datasets = Dataset.objects.order_by('-uploaded_at')
    if datasets.count() > 5:
        # Get the IDs of the first 5
        keep_ids = list(datasets[:5].values_list('id', flat=True))
        # Delete the rest
        Dataset.objects.exclude(id__in=keep_ids).delete()
