from helper import Settings
class BaseController:
    def __init__(self):
        self.app_settings = Settings.get_settings()
