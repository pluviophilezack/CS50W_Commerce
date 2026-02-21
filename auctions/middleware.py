import zoneinfo
from django.utils import timezone

class TimezoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 1. 從 Cookie 中嘗試讀取我們剛才存的 'user_timezone'
        tzname = request.COOKIES.get("user_timezone")
        
        if tzname:
            try:
                # 2. 如果時區名稱合法，就「激活」它
                # 這會讓該次 Request 所有的渲染都使用這個時區
                timezone.activate(zoneinfo.ZoneInfo(tzname))
            except Exception:
                # 如果時區無效（例如被惡意竄改），則維持預設
                timezone.deactivate()
        else:
            # 沒有 Cookie 時使用 settings.py 的預設值
            timezone.deactivate()

        return self.get_response(request)