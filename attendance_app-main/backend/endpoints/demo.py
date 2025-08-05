import sys, os
# Add the root path (parent of backend/) to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
print(os.path.abspath(os.path.join(os.path.dirname(__file__))))
from datascience.Validation_Encodings import register_face

result = register_face("asdf", 21)
print(f"{result=}")