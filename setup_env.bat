@echo off
echo Creation de l'environnement virtuel...
python -m venv venv
echo Activation de l'environnement...
call venv\Scripts\activate.bat
echo Installation des dependances...
pip install --upgrade pip
pip install -r requirements.txt
echo Environnement pret !
pause