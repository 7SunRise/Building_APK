[app]
requirements = python3,kivy,pyjnius,android-notify,opencv,numpy,plyer
services = ScriptService:service.py:foreground:foregroundServiceType=mediaProjection

# Включение Java-исходников и XML-ресурсов в сборку
android.add_src = src/main/java
android.add_resources = res/xml

# Дополнительные разрешения
android.permissions = FOREGROUND_SERVICE,FOREGROUND_SERVICE_MEDIA_PROJECTION,POST_NOTIFICATIONS,BIND_ACCESSIBILITY_SERVICE

# Внедрение дополнений в AndroidManifest (сервисы)
android.extra_manifest_application_xml = ./extra_manifest_application.xml

android.apptheme = "@android:style/Theme.Translucent.NoTitleBar"