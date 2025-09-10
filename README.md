## PAC-FOVE (beta_stable_0.7) ![Badge en Desarollo](https://img.shields.io/badge/VERSION-0.7%20-yellow) ![Badge en Desarollo](https://img.shields.io/badge/ESTADO-beta_estable%20-green) ![Badge en Desarollo](https://img.shields.io/badge/LICENCIA-mpl2.0%20-red) 


_Es una herramienta de post-procesamiento de archivos de salida de simulaciones dinámicas obtenidas en motores cálculos avanzados de luz natural (Radiance). Las métricas dinámicas incorporadas a esta herramienta son: CDI y sCDI._

### Requisitos

```
Windows or Mac OS or Linux operating system:
Python 3.9-3.11
Numpy 1.22.4
Pandas 1.5.0
Matplotlib 3.6.0
Visual Studio Code
```
Las versiones indicadas son las mínimas requeridas, pero se pueden utilizar las versiones más recientes tanto de Python como de las librerías.

### Instalación

Para instalar Python dirijase al siguiente link (https://www.python.org/downloads/). Descargue la versión correspondiente para su sistema operativo, ejecute el instalador y siga los pasos indicados.

Una vez instalado Python, proceda a intalar las librerías mencionadas anteriormente de la siguiente manera:

Abra una Terminal y ejecute la siguiente línea:

```
pip install matplotlib numpy pandas
```
Si se le consulta confirmación para continuar con la instalación de alguna de las librerías indicadas, favor de indicar que "SI".

Para instalar Visual Studio Code, dirijase al siguiente link (https://code.visualstudio.com/Download)

Descargue la versión correspondiente para su sistema operativo, ejecute el instalador y siga los pasos indicados.

Ya está listo para correr la aplicación PAC-FOVE!!!

### Flujo de trabajo

Ingresar a la capeta donde se instaló 'pac_phos4d'

```
cd pac_fove
```

Activar el entorno virtual

```
source env/bin/activate
```

Ingresar a la capeta descargada 'PAC-FOVE'

```
cd ./PAC-FOVE/
```

En el caso de usuario Windows defina las siguientes carpetas y comente 'OS Mac o Linux' (línea 52-54) en el archivo 'pac_fove.py'

```
40 # FILES PATHS
41 ''' 
42 filePathData: directory path to simulations to process
43 fileNameDataSet: output filename
44 filePathSchedule: directory path and name of schedule file
45 '''
46 # OS Windows
47 filesPathData = "H:\\modelo 0.1-0.9\\"
48 fileNameDataSet = "FV_dataset_CDI-sCDI.csv"
49 filePathSchedule = ".\\schedule_example_annual_8-18.csv"
50
51 # OS Mac or Linux
52 #filesPathData = "./modelo 0.1-0.9/"
53 #filesPathProcesados = "./FV_dataset_CDI-sCDI.csv"
54 #filePathsImagen = "./schedule_example_annual_8-18.csv"
```
En el caso de usuarios OS Mac o Linux, comente 'OS Windows' (47-49)

Ejecutar el post-procesamiento

```
python3 pac_fove.py
```
A los resultados se puede acceder desde:

```
./FV_dataset_CDI-sCDI.csv
```

### Autores

**Ing. Emanuel R. Schumacher**. Personal de Apoyo. Instituto de Ambiente, Hábitat y Energía (INAHE), CONICET, Mendoza, Argentina. Enlaces de interés: [CONICET](https://www.conicet.gov.ar/new_scp/detalle.php?id=57001&keywords=Emanuel%2BSchumacher&datos_academicos=yes)

**Dr. Juan Manuel Monteoliva**. Investigador Asistente. Instituto de Ambiente, Hábitat y Energía (INAHE), CONICET, Mendoza, Argentina. Enlaces de interés: [CONICET](https://www.conicet.gov.ar/new_scp/detalle.php?id=33083&datos_academicos=yes) - [ResearchGate](https://www.researchgate.net/profile/Juan-Manuel-Monteoliva).

### Financiamiento

Esta investigación fue apoyada por el Consejo Nacional de Investigaciones Científicas y Técnicas (CONICET, Argentina) - **PIBAA 2872021010-0031CO** y la Agencia Nacional de Investigaciones Científicas y Tecnológicas Promoción (ANPCyT, Argentina) - **PICT 2019-04356**. La fuente de financiación no participó en el diseño de este estudio; en la recopilación, análisis e interpretación de datos; en la redacción del informe; o en la decisión de someter 

### Licencia

Mozilla 2.0  	https://www.mozilla.org/en-US/MPL/2.0/
