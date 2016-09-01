import pytest


@pytest.fixture
def owner(request):
    """
    Create a dummy User. User will be deleted immediately after the end of the
    of calling test function
    :param request:
    :return:
    """
    import ipdb
    ipdb.set_trace()
    from mist.core import config
    config.MONGO_DB = 'mongoenginetest'
    from mist.core.user.models import Owner, User
    user = User()
    user.email = 'owner@mist.io'
    user.set_password('owner1!')
    user.first_name = 'Ampla'
    user.last_name = 'oumplas'
    user.save()

    def fin():
        user.delete()

    request.addfinalizer(fin)
    return user

