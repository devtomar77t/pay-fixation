from django.db import models
from django.core.exceptions import ValidationError
from .engine import RULES

class Commission(models.Model):
    name = models.CharField(max_length=20, unique=True)
    method = models.CharField(max_length=10, choices=[("old4", "4th CPC style"), ("old5", "5th CPC style"),
        ("sixth", "6th CPC style (grade pay)"), ("matrix", "Pay matrix (7th onwards)")])
    effective = models.DateField("effective date")
    factor = models.DecimalField("fitment factor", max_digits=5, decimal_places=3, default=1)
    percent = models.DecimalField("increment %", max_digits=5, decimal_places=2, default=3)
    params = models.JSONField("other numbers", default=dict, blank=True)
    def __str__(self): return self.name

class Level(models.Model):
    commission = models.ForeignKey(Commission, models.CASCADE)
    name = models.CharField("scale / grade pay / level", max_length=60)
    step = models.PositiveIntegerField("fixed increment (4th/5th)", default=0)
    cells = models.TextField("table stages, comma separated", blank=True)
    class Meta:
        unique_together = ("commission", "name")
        ordering = ("commission", "id")
    def numbers(self): return sorted(int(x) for x in self.cells.split(",") if x.strip())
    def clean(self):
        try: self.numbers()
        except ValueError: raise ValidationError({"cells": "Use whole numbers separated by commas."})
    def __str__(self): return f"{self.commission} | {self.name}"

class Employee(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField("PNO", max_length=30, blank=True)
    def __str__(self): return f"{self.name} {self.code}"

class Event(models.Model):
    employee = models.ForeignKey(Employee, models.CASCADE, related_name="events")
    order = models.PositiveIntegerField()
    level = models.ForeignKey(Level, models.PROTECT)
    rule = models.CharField(max_length=12, choices=RULES)
    date = models.DateField(null=True, blank=True)
    pay = models.PositiveIntegerField("manual pay", null=True, blank=True)
    leave_days = models.IntegerField("days to add (LWP)", default=0)
    class Meta: ordering = ("order", "id")
