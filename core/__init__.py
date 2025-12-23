import pymysql

# 1. Driver Fix
pymysql.install_as_MySQLdb()

# 2. Fake Driver Version (Django ko khush karne ke liye)
import MySQLdb
MySQLdb.version_info = (2, 2, 7, 'final', 0)
MySQLdb.__version__ = '2.2.7'

# 3. DATABASE VERSION CHECK BYPASS (MariaDB 10.6 error hatane ke liye)
from django.db.backends.mysql.base import DatabaseWrapper
DatabaseWrapper.check_database_version_supported = lambda self: None

# 4. SQL SYNTAX FIX (RETURNING error hatane ke liye)
from django.db.backends.mysql.features import DatabaseFeatures
DatabaseFeatures.can_return_columns_from_insert = False