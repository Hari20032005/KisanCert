import sys, os
sys.path.insert(0, "/Users/hariharansundaramoorthy/Documents/my projects/kisancert")
import src.rules.engine as E
E.EntitlementEngine.__init__.__defaults__ = (sys.argv[1],)
import pytest
sys.exit(pytest.main(["-p", "no:cacheprovider", "-q", "-x", "--no-header", "-W", "ignore", "-o", "addopts=", os.path.dirname(os.path.abspath(__file__)) + "/test_properties.py"]))
