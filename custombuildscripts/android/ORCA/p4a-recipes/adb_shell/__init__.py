from pythonforandroid.recipe import PythonRecipe


class AdbShellRecipe(PythonRecipe):
    version = '0.4.4'
    url = f'https://pypi.python.org/packages/source/a/adb-shell/adb_shell-{version}.tar.gz'
    depends = ['setuptools']
    call_hostpython_via_targetpython = False


recipe = AdbShellRecipe()
