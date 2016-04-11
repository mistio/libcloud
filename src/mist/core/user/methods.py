from mist.core.user.models import Promo, User


def get_all_promos():
    return Promo.objects()


def get_all_users(mongo_uri=None):
    return User.objects()


def get_users_count(mongo_uri=None, confirmed=False):
    "return the number of all users, optionally confirmed only users"
    if confirmed:
        return User.objects(status="confirmed").count()
    else:
        return User.objects().count()
