from django.db import models

from django.db import models

class ProcessedRow(models.Model):
    row_number = models.IntegerField(unique=True)
    name = models.CharField(max_length=255)
    mobile = models.CharField(max_length=50)
    processed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Row {self.row_number} - {self.name}"