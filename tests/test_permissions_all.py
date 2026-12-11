import sekai_py

from functools import reduce
from operator import or_

def test_permissions_all():
    assert sekai_py.Permissions.all().value == reduce(or_, sekai_py.Permissions.VALID_FLAGS.values())
