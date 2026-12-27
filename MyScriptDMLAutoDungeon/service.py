# from android_notify import Notification
# from android.broadcast import BroadcastReceiver
# from android_notify.config import get_package_name

# package = get_package_name()

# def update_status_notification(context, intent):
#     action = intent.getAction()
#     if action == package + ".ACTION_START":
#         # ... логика запуска ...
#         notification.updateMessage("Запущен")
#     elif action == package + ".ACTION_STOP":
#         # ... логика остановки ...
#         notification.updateMessage("Выключено")

# notification = Notification(
#     title="Управление скриптом",
#     message="Выключено",
#     channel_id="script_channel",
# )

# receiver = BroadcastReceiver(update_status_notification, actions=[package + ".ACTION_START", package + ".ACTION_STOP"])
# receiver.start()

# notification.addButton("Start", action=package + ".ACTION_START", dynamic=True)
# notification.addButton("Stop", action=package + ".ACTION_STOP", dynamic=True)

# # Запуск foreground-сервиса с правильным типом для MediaProjection
# notification.start_foreground_service(service_types=["mediaProjection"])

#------------------------------------------------------------------------------------------------------------------

# from android_notify import Notification
# from android.broadcast import BroadcastReceiver
# from android_notify.config import get_package_name

# package = get_package_name()

# def update_status_notification(context, intent):
    
#     action = intent.getAction()
#     if action == package + ".ACTION_START":
#         # ... логика запуска ...
#         notification.updateMessage("Запущен")
#     elif action == package + ".ACTION_STOP":
#         # ... логика остановки ...
#         notification.updateMessage("Выключено")

# notification = Notification(
#     title="Управление скриптом",
#     message="Выключено",
#     channel_id="script_channel",
# )

# receiver = BroadcastReceiver(update_status_notification, actions=[package + ".ACTION_START", package + ".ACTION_STOP"])
# receiver.start()

# notification.addButton("Start", action=package + ".ACTION_START", dynamic=True)
# notification.addButton("Stop", action=package + ".ACTION_STOP", dynamic=True)

# # Запуск foreground-сервиса с правильным типом для MediaProjection
# notification.start_foreground_service(service_types=["mediaProjection"])

#---------------------------------------------------------------------------------------------------------------------

import time
from jnius import autoclass
from android.content import Intent
from android_notify import Notification
from android.broadcast import BroadcastReceiver
from android_notify.config import get_package_name, get_python_service

package = get_package_name()
ScreenCapture = autoclass('org.example.automation.ScreenCapture')

# Глобальное состояние процесса сервиса
capture_instance = None
permission_intent = None   # сюда main.py шлёт разрешение
is_running = False

notification = Notification(
    title="Управление скриптом",
    message="Ожидание разрешения",
    channel_id="script_channel",
)

def on_permission_received(context, intent):
    """main.py присылает сюда permission Intent после согласия пользователя."""
    global permission_intent
    try:
        perm = intent.getParcelableExtra("resultIntent")
        if perm is not None:
            permission_intent = perm
            notification.updateMessage("Разрешение получено. Готов к запуску")
            print("[service] Permission intent received")
        else:
            print("[service] Permission intent is null")
    except Exception as e:
        print(f"[service] Error parsing permission: {e}")

def on_button(context, intent):
    global capture_instance, is_running, permission_intent
    action = intent.getAction()

    if action == package + ".ACTION_START":
        if permission_intent is None:
            notification.updateMessage("Нужно разрешение из приложения")
            print("[service] START: no permission, tell main.py to request")
            # Просим main.py показать диалог разрешения
            service = get_python_service()
            trigger = Intent()
            trigger.setAction("org.example.automation.REQUEST_PERMISSION")
            service.sendBroadcast(trigger)
            return

        if is_running:
            print("[service] START: already running")
            return

        try:
            service = get_python_service()
            capture_instance = ScreenCapture()
            capture_instance.init(service, permission_intent)
            ScreenCapture.requestSave()      # сохранится на следующем кадре
            is_running = True
            notification.updateMessage("Запущен")
            print("[service] Capture started, save requested")
        except Exception as e:
            notification.updateMessage(f"Ошибка: {e}")
            print(f"[service] init error: {e}")

    elif action == package + ".ACTION_STOP":
        if capture_instance is not None:
            try:
                capture_instance.stop()
            except Exception as e:
                print(f"[service] stop error: {e}")
            capture_instance = None
        is_running = False
        permission_intent = None   # после stop() токен недействителен
        notification.updateMessage("Выключено")
        print("[service] Capture stopped")

button_receiver = BroadcastReceiver(on_button, actions=[
    package + ".ACTION_START",
    package + ".ACTION_STOP",
])
button_receiver.start()

permission_receiver = BroadcastReceiver(on_permission_received, actions=[
    "org.example.automation.PERMISSION_GRANTED",
])
permission_receiver.start()

notification.addButton("Start", action=package + ".ACTION_START", dynamic=True)
notification.addButton("Stop", action=package + ".ACTION_STOP", dynamic=True)

notification.start_foreground_service(service_types=["mediaProjection"])
print("[service] Foreground service started")

# Держим процесс сервиса живым
while True:
    time.sleep(1)