import json
from core.models import SystemMaster


def global_data(request):
    address = SystemMaster.objects.get(name="ADDRESS").value
    mob = SystemMaster.objects.get(name="MOBILE").value
    email = SystemMaster.objects.get(name="EMAIL").value
    social = SystemMaster.objects.get(name="SOCIAL").value

    return  {
            "add":address,
            "mob":mob,
            "email":email,
            "social":json.loads(social)
        }
