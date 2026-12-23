import json
from pathlib import Path
from django.core.management.base import BaseCommand
from pay.models import Commission, Level

class Command(BaseCommand):
    help = "Load starting pay tables. Never overwrites your edits."
    def handle(self, *a, **k):
        for c in json.loads((Path(__file__).parents[2] / "seed.json").read_text()):
            levels = c.pop("levels")
            com, _ = Commission.objects.get_or_create(name=c.pop("name"), defaults=c)
            for l in levels:
                Level.objects.get_or_create(commission=com, name=l.pop("name"), defaults=l)
        self.stdout.write("Pay tables loaded")
