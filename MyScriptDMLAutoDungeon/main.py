# from android import mActivity
# from jnius import autoclass

# from android_notify import Notification
# from android_notify.config import get_python_service, get_package_name
# from android_notify.internal.java_classes import BuildVersion, autoclass

# import threading



# # Функция создания уведомления и фоновой задачи
# def create_control_notification():



# 	# Создание фонового сервиса
# 	#-------------------------------------------------------------------------------------
# 	context = mActivity.getApplicationContext()
# 	service_name = "AutoDungeonScript"
# 	service = autoclass(context.getPackageName() + '.Service' + service_name.capitalize())
# 	service.start(mActivity, "")
# 	#-------------------------------------------------------------------------------------



# 	# Создание канала, создание уведомления с слушателем и связка уведомления с фоновым сервисом
# 	#-------------------------------------------------------------------------------------
# 	service = get_python_service()
# 	foreground_type = 0

# 	if BuildVersion.SDK_INT >= 34:
# 		ServiceInfo = autoclass("android.content.pm.ServiceInfo")
# 		foreground_type = ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE

# 	Notification.createChannel(
#     	id="script_channel",
#     	name="AutoDungeon",
#     	description="For controlling start/stop script",
# 	)

# 	notification = Notification(
#     	title="Управление скриптом",
#     	name="My created script",
#     	channel_id="script_channel",
# 		message="Выключено",
# 	)

# 	builder = notification.fill_args(persistent=True, close_on_click=False)

# 	package = get_package_name()

# 	receiver = BroadcastReceiver(update_status_notification, actions=[package + ".ACTION_START", package + ".ACTION_STOP"],)
# 	receiver.start()

# 	notification.addButton("Start", action=package + ".ACTION_START", dynamic=True)
# 	notification.addButton("Stop", action=package + ".ACTION_STOP", dynamic=True)

# 	service.startForeground(notification.id, builder.build(), foreground_type)
# 	service.setAutoRestartService(True)
# 	#-------------------------------------------------------------------------------------



# 	# Взаимодействие с уведомлением и вызов соответствующих действий
# 	#-------------------------------------------------------------------------------------
# 	def update_status_notification(context, intent):
		
# 		global worker
# 		chosed_action = intent.getAction()
		
# 		if chosed_action.endswith(".ACTION_START"):

# 			if worker is not None and worker.is_alive():
# 				return
			
# 			stop_event.clear()
# 			worker = threading.Thread(target=logic_of_script, daemon=True)
# 			worker.start()
# 			notification.updateMessage("Включено")

# 		elif chosed_action.endswith(".ACTION_STOP" ):
# 			stop_event.set()
# 			notification.updateMessage("Выключено")
# 	#-------------------------------------------------------------------------------------



# 	# Основная логика всего скрипта
# 	#-------------------------------------------------------------------------------------
# 	stop_event = threading.Event()
# 	worker = None

# 	def logic_of_script():
		
# 		while not stop_event.is_set():

# 			pass

# 			stop_event.wait(1.0)





#------------------------------------------------------------------------------------------

# from jnius import autoclass, cast

# ScreenCapture = autoclass('org.example.automation.ScreenCapture')
# PythonActivity = autoclass('org.kivy.android.PythonActivity')
# activity = PythonActivity.mActivity

# capture = ScreenCapture()
# # permissionResultData получается через startActivityForResult после диалога MediaProjection
# # capture.init(activity, permissionResultData)



# from jnius import autoclass

# AutoAccessibilityService = autoclass('org.example.automation.AutoAccessibilityService')

# # Тап по координатам (в физических пикселях)
# AutoAccessibilityService.tap(540, 960)

# # Свайп
# AutoAccessibilityService.swipe(540, 1500, 540, 500, 300)

#----------------------------------------------------------------------------------------------

# from jnius import autoclass, cast

# # Получаем необходимые классы Java
# ScreenCapture = autoclass('org.example.automation.ScreenCapture')
# PythonActivity = autoclass('org.kivy.android.PythonActivity')
# Context = autoclass('android.content.Context')

# ServiceClass = autoclass('org.test.myapp.ServiceScriptService')
# mActivity = autoclass('org.kivy.android.PythonActivity').mActivity

# # Запуск сервиса
# ServiceClass.start(mActivity, '')

# # Получаем контекст текущей Activity
# activity = PythonActivity.mActivity
# context = cast(Context, activity.getApplicationContext())

# # ... где-то в вашем коде, после того как получили Bitmap ...
# # Допустим, bitmap_obj - это ваш объект Bitmap, полученный из Java
# # finalBitmap = ...

# # Вызываем статический метод сохранения
# saved_path = ScreenCapture.saveBitmapToAppFolder(context, finalBitmap)

# if saved_path:
#     print(f"Скриншот сохранён: {saved_path}")
# else:
#     print("Ошибка сохранения скриншота")
    
#---------------------------------------------------------------------------------------

# from jnius import autoclass, cast

# # Получаем необходимые классы Java
# ScreenCapture = autoclass('org.example.automation.ScreenCapture')
# PythonActivity = autoclass('org.kivy.android.PythonActivity')
# Context = autoclass('android.content.Context')
# package_name = Context.getPackageName()

# service_class_name = f"{package_name}.ServiceScriptService"

# ServiceClass = autoclass(service_class_name)
# mActivity = autoclass('org.kivy.android.PythonActivity').mActivity

# # Запуск сервиса
# ServiceClass.start(mActivity, '')

# # Получаем контекст текущей Activity
# activity = PythonActivity.mActivity
# context = cast(Context, activity.getApplicationContext())

# # ... где-то в вашем коде, после того как получили Bitmap ...
# # Допустим, bitmap_obj - это ваш объект Bitmap, полученный из Java
# # finalBitmap = ...

# # Вызываем статический метод сохранения
# saved_path = ScreenCapture.saveBitmapToAppFolder(context, finalBitmap)

# if saved_path:
#     print(f"Скриншот сохранён: {saved_path}")
# else:
#     print("Ошибка сохранения скриншота")

#-------------------------------------------------------------------------------------------------

from jnius import autoclass
from android.permissions import request_permissions, Permission
from android import activity

PythonActivity = autoclass('org.kivy.android.PythonActivity')
BuildVersion = autoclass('android.os.Build$VERSION')

activity_ref = PythonActivity.mActivity


def request_notification_permission():
    if BuildVersion.SDK_INT >= 33:
        request_permissions([Permission.POST_NOTIFICATIONS])


def start_service_and_exit():
    # Запрашиваем разрешение на уведомления (Android 13+)
    request_notification_permission()

    # Запускаем сервис
    package_name = activity_ref.getPackageName()
    ServiceClass = autoclass(f'{package_name}.ServiceScriptService')
    ServiceClass.start(activity_ref, '')

    # Закрываем Activity — сервис продолжит работать
    activity_ref.finish()


# Выполняем сразу при старте процесса
start_service_and_exit()