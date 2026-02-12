# Geoportal de arbolado urbano

Especialziación en Sistemas de Información Geográfica, Universidad Distrital Francisco José de Caldas

# Aspectos del Backend

* Para que mantener un listado de las dependencias del proyecto:

    * pip freeze > requirements.txt

* Para instalar dependencias dedes un archivo:

    * pip install -r requirements.txt

* Puede usarse el archivo pyproject.toml (https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) usando paquetes como Poetry o uv

* Se recomienda crear **ambientes virtuales** de Python para el proyecto. Con esto se logra que el proyecto quede "iaslado" de las configuraciones del sistema y sea más simple manejar sus propias dependencias. Ver (https://docs.python.org/3/library/venv.html)

    * GNU/Linux:
        * python3 -m venv .myenv
        * source .myenv/bin/activate
    
    * Windows:
        * python -m venv .myenv
        * (A veces se requiere) Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
        * En cmd: .myenv\Scripts\activate.bat
        * En Powershell: .myenv\Scripts\Activate.ps1
    
    * Una vez configurado revisar desde la paleta de comandos de VSCode que el intérprete usado corresponda al del ambiente virtual.





