#-*- coding: utf-8 -*-
'''
SCRIPT PROCESAMIENTO DE ARCHIVOS PARA CÁLCULO DE MÉTRICA CDI Y sCDI

Es una herramienta de post-procesamiento de archivos de salida de simulaciones dinámicas obtenidas en motores cálculos avanzados de luz natural (Radiance). 
Las métricas dinámicas incorporadas a esta herramienta son: CDI y sCDI.

Los resultados de este cálculo se emplearán para el desarrollo de la aplicación Luz Natural con financiamiento "Fondos Verdes para la 
Sostenibilidad Ambiental”, otorgado por el Municipio de Capital y el Banco Galicia. 
Integrantes del proyecto
    PhD. Juan Manuel Monteoliva 
    PhD. Ayelén Villalba
    PhD. Stella Donato
    Lic. Dario Jaime 
    Eng. Emanuel R. Schumacher

Authors: 
    - PhD. Juan Manuel Monteoliva
    - ENg. Emanuel Ricardo Schumacher

Fecha inicio: 22/07/2024

'''
###### LIBRARIES ######
from datetime import datetime
import pandas as pd
import numpy as np
import os
import glob
from sys import exit
from io import StringIO
import matplotlib as mpl
import matplotlib.pyplot as plt
import multiprocessing
import time
import re

######  CONFIG PARAMETERS OF DYNAMIC METRICS   ######

# FILES PATHS
''' 
filePathData: directory path to simulations to process
fileNameDataSet: output filename
filePathSchedule: directory path and name of schedule file
'''
# OS Windows
filesPathData = "H:\\modelo 0.1-0.9\\"
fileNameDataSet = "FV_dataset_CDI-sCDI.csv"  # output file name
filePathSchedule = ".\\schedule_example_annual_8-18.csv"

# OS Mac or Linux
#filesPathData = "./example/Results/"
#filesPathProcesados = "./example/Results/pac_md/"
#filePathsImagen = "./example/Results/pac_md/"

# HEADERS && EXTENSIONS
extensionCSV = ".csv"
extensionPTS = ".pts"

# CDI  - Characteristic Daylight Illuminance and sCDI
'''
Esta métrica proporciona una interpretación inversa al DA. Ésta
no representa un porcentaje de tiempo correspondiente a una iluminancia objetivo (por ejemplo,
200 lux), si no una iluminancia de tarea (0lx, 50lx, 100lx, 200lx, 300lx, 500lx, 750lx, 1000lx,
2000lx) correspondiente al porcentaje de tiempo ocupado
'''
cdiPorcentajeSensores = 0.5 # fraction of sensor to consider for analysis CDI
scdiPorcentajeSensores = cdiPorcentajeSensores # fraction of sensor to consider for analysis sCDI

######  FUNCTIONS DECLARATION   ######

def splitFilenames(list):
    '''
    - EXTRACCIÓN DE IDENTIFICADOR DE LOS ARCHIVOS -

    Parámetos input
        list - lista con los paths de archivos bajo estudio
        
    Parámetros output
        lList - Elemento tipo lista, cada elemento es una lista cuyos elementos son los nombres de los directorios y archivo        
    '''
    underScore = "_"
    slash = "\\"
    exten = ".csv"

    lList = []
    lList = list.split(slash)
    
    return lList

def dmc_condicion_and_realHours(dfCondiciones, dmcRows):
    '''
    - CALCULO DE LAS CONDICIONES Y LAS CANTIDADES DE HORAS REALES - 

    Parámetros Input
        dfCondicion - Elemento tipo Pandas DataFrame con la condición de ocupación y periodo de analsis a tener en cuenta para el analisis de los sensores por cada hora
        dmcRows - Elemento tipo entero, indica la cantidad de filas (cada fila representa una hora a analizar) que tienen las listas ocupación y periodoAnalisis
    
    Parámetros Output
        dmcCondicion - Elemento tipo Pandas DataFrame, valores que puede adopotar son 0 ó 1
        dmcRealHours - Elemento tipo entero, indica la cantidad de horas reales a considerar de acuerdo a la ocupacion y periodoAnalisis
    '''
    
    dfRows = {'condicion': np.zeros(len(dfCondiciones.index))} 
    dmcCondicion = pd.DataFrame(dfRows)
    dmcRealHours = 0

    dmcCondicion.loc[((dfCondiciones['ocupacion'] == 1) & (dfCondiciones['periodoAnalisis'] == 1)), 'condicion'] = 1
    dmcRealHours = dmcCondicion["condicion"].sum()

    return dmcCondicion, dmcRealHours

def getCDIindex(dmcNsensors, dmcRows, dmcRealHours, dmcCondicion, dfResultados):
    '''
    - CALCULO DE PARÁMETRO CDI & sCDI
    Escala de valores de iluminancia: 0lx, 50lx, 100lx, 200lx, 300lx, 500lx, 750lx, 1000lx, 2000lx

    Inputs
        dmcNsensors -  cantidad de sensores 
        dmcRealHours - cantidad de horas a considerar # NOT USED
        dmcCondicion - condición de ocupación, y horas a considerar
        dfResultados - dataFrame con los valores de iluminancia de todos los sensores a analizar

    Output
        cdiValues - dataframe, valor de máxima iluminancia por sensor, segun escala
        sCDIvalues - porcentaje de sensores para cada rango de la escala indicada

    '''
    cdiMenor50 = np.zeros(dmcNsensors, dtype=float)
    cdiMayor50 = np.zeros(dmcNsensors, dtype=float)
    cdiMayor100 = np.zeros(dmcNsensors, dtype=float)
    cdiMayor200 = np.zeros(dmcNsensors, dtype=float)
    cdiMayor300 = np.zeros(dmcNsensors, dtype=float)
    cdiMayor500 = np.zeros(dmcNsensors, dtype=float)
    cdiMayor750 = np.zeros(dmcNsensors, dtype=float)
    cdiMayor1000 = np.zeros(dmcNsensors, dtype=float)
    cdiMayor2000 = np.zeros(dmcNsensors, dtype=float)

    cdiMenor50Aux = np.zeros(dmcNsensors, dtype=float)
    cdiMayor50Aux = np.zeros(dmcNsensors, dtype=float)
    cdiMayor100Aux = np.zeros(dmcNsensors, dtype=float)
    cdiMayor200Aux = np.zeros(dmcNsensors, dtype=float)
    cdiMayor300Aux = np.zeros(dmcNsensors, dtype=float)
    cdiMayor500Aux = np.zeros(dmcNsensors, dtype=float)
    cdiMayor750Aux = np.zeros(dmcNsensors, dtype=float)
    cdiMayor1000Aux = np.zeros(dmcNsensors, dtype=float)
    cdiMayor2000Aux = np.zeros(dmcNsensors, dtype=float)

    counts = np.zeros(dmcNsensors, dtype=float)

    cdiValues = np.zeros(dmcNsensors,dtype=float)
    cdiValue = 0.0
    sCDIvalues = { "0lx": 0, "50lx": 0, "100lx": 0, "200lx": 0, "300lx": 0, "500lx": 0, "750lx": 0, "1000lx": 0, "2000lx": 0 }
    cdi = ""

    # DETERMIANR LA CANTIDAD DE SENSORES CORRESPONDIENTE AL PORCETAJE SELECCIONADO
    cdiSensorsPercent = 100 * cdiPorcentajeSensores
    scdiSensorPercent = 100 * scdiPorcentajeSensores
    
    dfCDIVector = dfResultados[[dfResultados.columns[0]]].copy() # permite generar un array con la misma cantida de filas que el dataFrame que recibimos
    dfCDIVector[:] = 0

    st = datetime.now()
    for node in range(dfResultados.shape[1]):
        cdiMenor50[node] = np.count_nonzero((dfResultados[node] < 50) & (dmcCondicion['condicion'] == 1))
        cdiMayor50[node] = np.count_nonzero((dfResultados[node] >= 50) & (dmcCondicion['condicion'] == 1))
        cdiMayor100[node] = np.count_nonzero((dfResultados[node] >= 100) & (dmcCondicion['condicion'] == 1))
        cdiMayor200[node] = np.count_nonzero((dfResultados[node] >= 200) & (dmcCondicion['condicion'] == 1))
        cdiMayor300[node] = np.count_nonzero((dfResultados[node] >= 300) & (dmcCondicion['condicion'] == 1))
        cdiMayor500[node] = np.count_nonzero((dfResultados[node] >= 500) & (dmcCondicion['condicion'] == 1))
        cdiMayor750[node] = np.count_nonzero((dfResultados[node] >= 750) & (dmcCondicion['condicion'] == 1))
        cdiMayor1000[node] = np.count_nonzero((dfResultados[node] >= 1000) & (dmcCondicion['condicion'] == 1))
        cdiMayor2000[node] = np.count_nonzero((dfResultados[node] >= 2000) & (dmcCondicion['condicion'] == 1))

        cdiMenor50Aux[node] = cdiMenor50[node] * 100 / dmcRealHours
        cdiMayor50Aux[node] = cdiMayor50[node] * 100 / dmcRealHours
        cdiMayor100Aux[node] = cdiMayor100[node] * 100 / dmcRealHours
        cdiMayor200Aux[node] = cdiMayor200[node] * 100 / dmcRealHours
        cdiMayor300Aux[node] = cdiMayor300[node] * 100 / dmcRealHours
        cdiMayor500Aux[node] = cdiMayor500[node] * 100 / dmcRealHours
        cdiMayor750Aux[node] = cdiMayor750[node] * 100 / dmcRealHours
        cdiMayor1000Aux[node] = cdiMayor1000[node] * 100 / dmcRealHours
        cdiMayor2000Aux[node] = cdiMayor2000[node] * 100 / dmcRealHours

        if cdiMenor50Aux[node] >= cdiSensorsPercent:
            cdiValues[node] = 0
        if cdiMayor50Aux[node] >= cdiSensorsPercent:
            cdiValues[node] = 50
        if cdiMayor100Aux[node] >= cdiSensorsPercent:
            cdiValues[node] = 100
        if cdiMayor200Aux[node] >= cdiSensorsPercent:
            cdiValues[node] = 200
        if cdiMayor300Aux[node] >= cdiSensorsPercent:
            cdiValues[node] = 300
        if cdiMayor500Aux[node] >= cdiSensorsPercent:
            cdiValues[node] = 500
        if cdiMayor750Aux[node] >= cdiSensorsPercent:
            cdiValues[node] = 750
        if cdiMayor1000Aux[node] >= cdiSensorsPercent:
            cdiValues[node] = 1000
        if cdiMayor2000Aux[node] >= cdiSensorsPercent:
            cdiValues[node] = 2000
        
        if int(cdiValues[node]) == 0:
            sCDIvalues["0lx"] = sCDIvalues["0lx"] + 1
        if int(cdiValues[node]) == 50:
            sCDIvalues["50lx"] = sCDIvalues["50lx"] + 1
        if int(cdiValues[node]) == 100:
            sCDIvalues["100lx"] = sCDIvalues["100lx"] + 1
        if int(cdiValues[node]) == 200:
            sCDIvalues["200lx"] = sCDIvalues["200lx"] + 1
        if int(cdiValues[node]) == 300:
            sCDIvalues["300lx"] = sCDIvalues["300lx"] + 1
        if int(cdiValues[node]) == 500:
            sCDIvalues["500lx"] = sCDIvalues["500lx"] + 1
        if int(cdiValues[node]) == 750:
            sCDIvalues["750lx"] = sCDIvalues["750lx"] + 1
        if int(cdiValues[node] )== 1000:
            sCDIvalues["1000lx"] = sCDIvalues["1000lx"] + 1
        if int(cdiValues[node]) == 2000:
            sCDIvalues["2000lx"] = sCDIvalues["2000lx"] + 1

    
    for k in sCDIvalues:
        sCDIvalues[k] = sCDIvalues[k]*100/dmcNsensors 
    
    for k in sCDIvalues:
        cdiValue += sCDIvalues[k]
        cdi = k
        if (cdiValue >= cdiPorcentajeSensores*100):
            break
    
    cdi = cdi[:-2]
    cdi = int(cdi)
    
    return cdiValues, sCDIvalues, cdi

def getFilesPath(directorio_principal, extension):
    """
    Obtiene una lista con las rutas de todos los archivos con la extension indicada.CSV en subcarpetas de un directorio principal.
    Provide a list of file paths wich has the "extension" declared in the arguments

    Args:
        main_root directorio_principal: La ruta del directorio principal.
        extension: files extension, format ".CSV", ".TXT", etc...

    Returns:
        Lista con las rutas completas de todos los archivos .CSV encontrados.

    """
    rutas_csv = []
    for ruta_raiz, subdirectorios, archivos in os.walk(directorio_principal):
        for archivo in archivos:
            if archivo.endswith(extension):
                ruta_completa = os.path.join(ruta_raiz, archivo)
                rutas_csv.append(ruta_completa)
    return rutas_csv

def getAngleFromFilename(angle: str) -> int:
    match = re.search(r'\((.*?)\)', angle)
    if match:
        return int(match.group(1))
    else:
        return 999

def getCityFromFilename(city: str) -> str:
    underScore = "_"
    hyphen = "-"
    slash = "\\"
    exten = ".csv"
    elements = []     

    elements = city.split(hyphen)
    
    return elements[0]

def getWPfromFilename(wpString: str) -> int:    
    underScore = "_"
    hyphen = "-"
    slash = "\\"
    exten = ".csv"

    elements = []
    actualWP = []

    elements = wpString.split(hyphen) 
    actualWP = elements[1].split(underScore)      
    wp = actualWP[1][0:-(len(exten))]
    
    return wp

def getTVfromFilename(tvString: str) -> int:
    elements = []    
    try:
        elements = tvString.split("TV")
        tv = elements[1]
    except:
        tv = 99

    return tv

def getInputVariablesDegrees(source: str) -> dict:
    #tempo = datetime.now()
    parameters ={'city': '', 
                 'wp': 0,
                 'TV': 0,
                 'angle': 0
                }
    
    pathInSegments = splitFilenames(source)

    parameters["city"] = getCityFromFilename(pathInSegments[-1])
    parameters["wp"] = getWPfromFilename(pathInSegments[-1])
    print(f"STRING >> {pathInSegments[-4]}\n")
    parameters["TV"] = getTVfromFilename(pathInSegments[-4])
    parameters["angle"] = getAngleFromFilename(pathInSegments[-3])

    return parameters

def getInputVariablesDegrees2(source: str) -> dict:
    parameters ={'city': '', 
                 'wp': 0,
                 'TV': 0,
                 'angle': 0
                }
    
    underScore = "_"
    hyphen = "-"
    slash = "\\"
    exten = ".csv"
        
    pathInSegments = splitFilenames(source)

    #parameters["city"] = getCityFromFilename(pathInSegments[-1])
    auxCityWP = pathInSegments[-1].split(hyphen)
    parameters["city"] = auxCityWP[0]   
    
    #parameters["wp"] = getWPfromFilename(pathInSegments[-1])
    actualWP = []
    actualWP = auxCityWP[1].split(underScore)      
    parameters["wp"] = actualWP[1][0:-(len(exten))]


    #parameters["TV"] = getTVfromFilename(pathInSegments[-4])
    try:
        tvAux = pathInSegments[-4].split("TV")
        parameters["TV"] = tvAux[1] 
    except:
        print(f"ARCHIVO QUE FALLA DE TV >> {source}\n")
        parameters["TV"] = 99

    '''tvAux = pathInSegments[-4].split("TV")
    parameters["TV"] = tvAux[1]'''
    #print(f"SOURCE >> {source} ")
    #print(f"TV >> {tvAux[1]} ")

    #parameters["angle"] = getAngleFromFilename(pathInSegments[-3])

    match = re.search(r'\((.*?)\)', pathInSegments[-3])
    if match:
        parameters["angle"] = int(match.group(1))
    else:
        parameters["angle"] = 999

    #print(f"LOS SEGMENTOS DEL PATHFILES SON \n {pathInSegments}")
    #print(f"LOS PARAMETROS SON >> \n {parameters}")

    return parameters
    
def parallelPrcessingCDI(pFile, pdfCondiciones, pdmcCantFilasSchedule) -> dict:  

    pdfResults = pd.read_csv(pFile, sep=',', header=None)   
    pdmcNsensors = len(pdfResults.axes[1])
    dmcCantFilasResultados = len(pdfResults.axes[0])
    
    if dmcCantFilasResultados == pdmcCantFilasSchedule:
        pdmcRows = dmcCantFilasResultados
    elif dmcCantFilasResultados >= pdmcCantFilasSchedule:
        pdmcRows = pdmcCantFilasSchedule
    else:
        pdmcRows = dmcCantFilasResultados
    
    pdmcCondicion, pdmcRealHours = dmc_condicion_and_realHours(pdfCondiciones, pdmcRows)

    pcdiList, psCDI, pcdi = getCDIindex(pdmcNsensors, pdmcRows, pdmcRealHours, pdmcCondicion, pdfResults)

    inputVariables = { 'city': '', 
                        'wp': 0,
                        'TV': 0,
                        'angle': 0
                        }
    
    #print(f"ARCHIVO PROCESADO >> {pFile}")
    inputVariables = getInputVariablesDegrees2(pFile)

    presultados = {
                "filename" : pFile,  
                "city": inputVariables["city"],
                "WP": inputVariables["wp"],
                "TV": inputVariables["TV"],
                "angle": inputVariables["angle"],               
                "CDI": pcdi,
                "sCDI-0lx": psCDI['0lx'],
                "sCDI-50lx": psCDI['50lx'],
                "sCDI-100lx": psCDI['100lx'],
                "sCDI-200lx": psCDI['200lx'],
                "sCDI-300lx": psCDI['300lx'],
                "sCDI-500lx": psCDI['500lx'],
                "sCDI-750lx": psCDI['750lx'],
                "sCDI-1000lx": psCDI['1000lx'],
                "sCDI-2000lx": psCDI['2000lx']                
            }                 
    
    return presultados

def monoCoreProcessingCDI(files, conditions, horasConsideradas) -> dict:
    fileName = []
    cdi_value = []
    sCDI_0lx = []
    sCDI_50lx = []
    sCDI_100lx = []
    sCDI_200lx = []
    sCDI_300lx = []
    sCDI_500lx = []
    sCDI_750lx = []
    sCDI_1000lx = []
    sCDI_2000lx = []

    for file in files:
        dfResults = pd.read_csv(file, sep=',', header=None)   
        dmcNsensors = len(dfResults.axes[1])
        dmcCantFilasResultados = len(dfResults.axes[0])
        
        if dmcCantFilasResultados == horasConsideradas:
            dmcRows = dmcCantFilasResultados
        elif dmcCantFilasResultados >= horasConsideradas:
            dmcRows = horasConsideradas
        else:
            dmcRows = dmcCantFilasResultados
        
        dmcCondicion, dmcRealHours = dmc_condicion_and_realHours(conditions, dmcRows)
        
        #print(f"Horas simuladas: {dmcRows}")    
        #print(f"Horas de Uso: {dmcRealHours} \n")
            
        cdiList, sCDI, cdi = getCDIindex(dmcNsensors, dmcRows, dmcRealHours, dmcCondicion, dfResults)

        fileName.append(file)
        cdi_value.append(cdi)
        sCDI_0lx.append(sCDI['0lx'])
        sCDI_50lx.append(sCDI['50lx'])
        sCDI_100lx.append(sCDI['100lx'])
        sCDI_200lx.append(sCDI['200lx'])
        sCDI_300lx.append(sCDI['300lx'])
        sCDI_500lx.append(sCDI['500lx'])
        sCDI_750lx.append(sCDI['750lx'])
        sCDI_1000lx.append(sCDI['1000lx'])
        sCDI_2000lx.append(sCDI['2000lx'])

    resultados = {
                    "filename" : fileName,                 
                    "CDI": cdi_value,
                    "sCDI-0lx": sCDI_0lx,
                    "sCDI-50lx": sCDI_50lx,
                    "sCDI-100lx": sCDI_100lx,
                    "sCDI-200lx": sCDI_200lx,
                    "sCDI-300lx": sCDI_300lx,
                    "sCDI-500lx": sCDI_500lx,
                    "sCDI-750lx": sCDI_750lx,
                    "sCDI-1000lx": sCDI_1000lx,
                    "sCDI-2000lx": sCDI_2000lx                
                }
    
    return resultados
    
def multiCoreProcessingCDI (pLista, pCondiciones, pHoras) -> dict:
    with multiprocessing.Pool(processes= multiprocessing.cpu_count()) as pool:
        pResultados = pool.starmap(parallelPrcessingCDI, [(pFile, pCondiciones, pHoras) for pFile in pLista])
    
    return pResultados

''' - MAIN START - '''

if __name__ == '__main__': 
    print("#########   CALC OF DYNAMIC LIGHT METRICS CDI & sCDI    ######### \n")    
    fileName = []
    cdi_value = []
    sCDI_0lx = []
    sCDI_50lx = []
    sCDI_100lx = []
    sCDI_200lx = []
    sCDI_300lx = []
    sCDI_500lx = []
    sCDI_750lx = []
    sCDI_1000lx = []
    sCDI_2000lx = []

    startTime = datetime.now()
    filePathList = getFilesPath(filesPathData, extensionCSV)    
    print(f"START TIME >> {startTime}")
    print(f"El tiempo de busqueda de archivos fue >> {datetime.now() - startTime}")
    print(f"NUMBER OF FILES TO PROCCESS >> {len(filePathList)}")
    print(f"OUTPUT FILE NAME >> {fileNameDataSet}")

    dfSchedule = pd.read_csv(filePathSchedule, sep=',', header=None)
    dmcCantFilasSchedule = len(dfSchedule.axes[0])

    # Extraemos los valores de ocupacion y periodo de analisis
    dfCondiciones = dfSchedule.loc[:,[3,4]] # columna 3 representa la condicion de ocupacion, columna 4 representa la condicion de periodo de analisis
    dfCondiciones.columns = ['ocupacion', 'periodoAnalisis']
            
    ###   REALIZAMOS EL CALCULO DE LAS METRICAS   ###

    ### SINGLE CORE PROCESSING ###
    print("STARTING SINGLE CORE PROCESSING ...")
    startTime = datetime.now()
    resultadosMonoCore = monoCoreProcessingCDI(filePathList, dfCondiciones, dmcCantFilasSchedule)
    dfUnificados = pd.DataFrame(resultadosMonoCore)
    dfUnificados.to_csv(fileNameDataSet)
    print(f"SINGLE CORE COMPUTE TIME >> {datetime.now()-startTime}")

    ### MULTI CORE PROCESSING ###
    print("STARTING MULTICORE PROCESSING ...")
    startTime = datetime.now()
    pResultados = []
    pResultados = multiCoreProcessingCDI(filePathList, dfCondiciones, dmcCantFilasSchedule)
    pdfUnificados = pd.DataFrame(pResultados)    
    pdfUnificados.to_csv(fileNameDataSet)
    print(f"MULTICORE COMPUTE TIME >> {datetime.now()-startTime}")
