from pythonforandroid.recipe import PythonRecipe

class Demjson3Recipe(PythonRecipe):
    version = '3.0.6'
    url = f'https://pypi.python.org/packages/source/d/demjson3/demjson3-{version}.tar.gz'
    depends = ['setuptools']
    call_hostpython_via_targetpython = False

recipe = Demjson3Recipe()
