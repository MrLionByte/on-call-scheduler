from django.contrib import admin
from .models import AnalyticsEvent, AnalyticsReport


admin.site.register(AnalyticsEvent)


admin.site.register(AnalyticsReport)