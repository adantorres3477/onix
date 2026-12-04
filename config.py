class Config:
    SECRET_KEY = "CORRIDOSTUMBADOS"
    DEBUG = True


class DevelopmentConfig(Config):
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = 'mysql'
    MYSQL_DB = 'onix'
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = 'adan.torres3465@alumnos.udg.mx'
    MAIL_PASSWORD = 'vzmxthdbbfogvipc'
    MAIL_DEFAULT_SENDER = ('onixApp','adan.torres3477@alumnos.udg.mx')


config = {
    "Development": DevelopmentConfig
}