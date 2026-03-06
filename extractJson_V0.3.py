import os
import json
import pandas as pd
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox

def procesar_dtes()
    root = tk.Tk()
    root.withdraw()

    user_id = simpledialog.askstring(Identificación, Ingrese su NRC o NIT (con o sin guiones))
    if not user_id
        print(No se ingresó NRCNIT. Saliendo del programa...)
        return
    
    user_name = simpledialog.askstring(Identificación, Ingrese su Nombre (o un apellido) para atrapar facturas de gastos que no traigan NIT)
    if user_name
        user_name = user_name.strip().upper()

    user_id_clean = user_id.replace(-, ).strip().upper()

    folder_path = filedialog.askdirectory(title=Seleccione la carpeta con los archivos JSON de los DTE)
    if not folder_path
        print(No se seleccionó ninguna carpeta. Saliendo del programa...)
        return

    compras = []
    ventas_contribuyentes = []
    ventas_consumidor = []
    anexo_162 = []
    gastos = []
    inconsistencias = [] 
    
    total_archivos = 0
    procesados = 0
    no_procesados = 0

    def clean_id(val)
        if val is not None
            return str(val).replace(-, ).strip().upper()
        else
            return 

    for filename in os.listdir(folder_path)
        if filename.lower().endswith(.json)
            total_archivos = total_archivos + 1
            filepath = os.path.join(folder_path, filename)
            procesado_exitosamente = False
            
            try
                try
                    with open(filepath, 'r', encoding='utf-8-sig') as f
                        doc = json.load(f)
                except UnicodeDecodeError
                    with open(filepath, 'r', encoding='latin-1') as f
                        doc = json.load(f)

                if dteJson in doc
                    doc_data = doc[dteJson]
                else
                    doc_data = doc

                if identificacion in doc_data
                    identificacion = doc_data[identificacion]
                else
                    identificacion = {}
                    
                if emisor in doc_data
                    emisor = doc_data[emisor]
                else
                    emisor = {}
                    
                if receptor in doc_data and doc_data[receptor] is not None
                    receptor = doc_data[receptor]
                else
                    receptor = {}
                    
                if resumen in doc_data
                    resumen = doc_data[resumen]
                else
                    resumen = {}
                
                if selloRecibido in doc
                    sello_recibido = doc[selloRecibido]
                elif selloRecibido in doc_data
                    sello_recibido = doc_data[selloRecibido]
                else
                    sello_recibido = None
                    
                tipo_dte = identificacion.get(tipoDte)
                
                emisor_nrc = clean_id(emisor.get(nrc))
                emisor_nit = clean_id(emisor.get(nit))
                emisor_numdoc = clean_id(emisor.get(numDocumento))
                emisor_ids = [emisor_nrc, emisor_nit, emisor_numdoc]
                
                receptor_nrc = clean_id(receptor.get(nrc))
                receptor_nit = clean_id(receptor.get(nit))
                receptor_numdoc = clean_id(receptor.get(numDocumento))
                receptor_ids = [receptor_nrc, receptor_nit, receptor_numdoc]

                if user_id_clean in emisor_ids
                    es_emisor = True
                else
                    es_emisor = False
                
                if user_id_clean in receptor_ids
                    es_receptor = True
                else
                    es_receptor = False
                    
                if es_receptor == False and user_name != 
                    nombre_receptor = str(receptor.get(nombre, )).upper()
                    if user_name in nombre_receptor
                        es_receptor = True

                # --- VALIDACIÓN 1 CLIENTE INCORRECTO ---
                if es_emisor == False and es_receptor == False
                    inconsistencias.append({
                        NOMBRE DEL ARCHIVO filename,
                        MOTIVO DEL RECHAZO El NITNRC no pertenece al cliente ingresado.,
                        NIT EMISOR emisor.get(nit),
                        NOMBRE EMISOR emisor.get(nombre),
                        NIT RECEPTOR receptor.get(nit) or receptor.get(numDocumento),
                        NOMBRE RECEPTOR receptor.get(nombre)
                    })

                # --- LIBRO DE COMPRAS (DTE 03) ---
                elif es_receptor == True and tipo_dte == 03
                    nit_proveedor = emisor.get(nit)
                    if nit_proveedor is None
                        nit_proveedor = emisor.get(numDocumento)
                        
                    compras.append({
                        FECHA DE EMISIÓN DEL DOCUMENTO identificacion.get(fecEmi),
                        CLASE DE DOCUMENTO 4. DOCUMENTO TRIBUTARIO ELECTRÓNICO (DTE),
                        TIPO DE DOCUMENTO tipo_dte,
                        NÚMERO DE DOCUMENTO identificacion.get(codigoGeneracion),
                        NIT O NRC DEL PROVEEDOR nit_proveedor,
                        NOMBRE DEL PROVEEDOR emisor.get(nombre),
                        COMPRAS INTERNAS EXENTAS resumen.get(totalExenta, 0),
                        INTERNACIONES EXENTAS YO NO SUJETAS 0,
                        IMPORTACIONES EXENTAS YO NO SUJETAS 0,
                        COMPRAS INTERNAS GRAVADAS resumen.get(totalGravada, 0),
                        INTERNACIONES GRAVADAS DE BIENES 0,
                        IMPORTACIONES GRAVADAS DE BIENES 0,
                        IMPORTACIONES GRAVADAS DE SERVICIOS 0
                    })
                    procesado_exitosamente = True

                # --- LIBRO DE VENTAS A CONTRIBUYENTES (DTE 03) ---
                elif es_emisor == True and tipo_dte == 03
                    nit_cliente = receptor.get(nrc)
                    if nit_cliente is None
                        nit_cliente = receptor.get(nit)
                    if nit_cliente is None
                        nit_cliente = receptor.get(numDocumento)
                        
                    ventas_contribuyentes.append({
                        FECHA DE EMISIÓN DEL DOCUMENTO identificacion.get(fecEmi),
                        CLASE DE DOCUMENTO 4. DOCUMENTO TRIBUTARIO ELECTRÓNICO (DTE),
                        TIPO DE DOCUMENTO tipo_dte,
                        NUMERO DE RESOLUCIÓN identificacion.get(numeroControl),
                        SERIE DEL DOCUMENTO sello_recibido,
                        NÚMERO DE DOCUMENTO identificacion.get(codigoGeneracion),
                        NÚMERO DE CONTROL INTERNO identificacion.get(numeroControl),
                        NIT O NRC DEL CLIENTE nit_cliente,
                        NOMBRE RAZÓN SOCIAL O DENOMINACIÓN receptor.get(nombre),
                        VENTAS EXENTAS resumen.get(totalExenta, 0),
                        VENTAS NO SUJETAS resumen.get(totalNoSuj, 0),
                        VENTAS GRAVADAS LOCALES resumen.get(totalGravada, 0)
                    })
                    procesado_exitosamente = True

                # --- LIBRO DE VENTAS A CONSUMIDOR FINAL (DTE 01) ---
                elif es_emisor == True and tipo_dte == 01
                    ventas_consumidor.append({
                        FECHA DE EMISIÓN identificacion.get(fecEmi),
                        CLASE DE DOCUMENTO 4. DOCUMENTO TRIBUTARIO ELECTRÓNICO (DTE),
                        TIPO DE DOCUMENTO tipo_dte,
                        NÚMERO DE RESOLUCIÓN identificacion.get(numeroControl),
                        SERIE DEL DOCUMENTO sello_recibido,
                        NUMERO DE CONTROL INTERNO DEL identificacion.get(codigoGeneracion),
                        NUMERO DE CONTROL INTERNO AL identificacion.get(codigoGeneracion),
                        NÚMERO DE DOCUMENTO (DEL) identificacion.get(codigoGeneracion),
                        NÚMERO DE DOCUMENTO (AL) identificacion.get(codigoGeneracion),
                        VENTAS EXENTAS resumen.get(totalExenta, 0),
                        VENTAS INTERNAS EXENTAS NO SUJETAS A PROPORCIONALIDAD 0,
                        VENTAS NO SUJETAS resumen.get(totalNoSuj, 0),
                        VENTAS GRAVADAS LOCALES resumen.get(totalGravada, 0)
                    })
                    procesado_exitosamente = True

                # --- ANEXO CASILLA 162 (DTE 07) ---
                elif es_receptor == True and tipo_dte == 07
                    if cuerpoDocumento in doc_data and len(doc_data[cuerpoDocumento])  0
                        fecha_emision = doc_data[cuerpoDocumento][0].get(fechaEmision)
                    else
                        fecha_emision = identificacion.get(fecEmi)

                    anexo_162.append({
                        NIT AGENTE emisor.get(nombre), 
                        FECHA DE EMISIÓN fecha_emision,
                        TIPO DE DOCUMENTO tipo_dte,
                        SERIE DE DOCUMENTO sello_recibido,
                        NÚMERO DE DOCUMENTO identificacion.get(codigoGeneracion),
                        MONTO SUJETO resumen.get(totalSujetoRetencion, 0),
                        MONTO DE LA RETENCIÓN 1% resumen.get(totalIVAretenido, 0)
                    })
                    procesado_exitosamente = True

                # --- GASTOS (DTE 01 donde somos receptor) ---
                elif es_receptor == True and tipo_dte == 01
                    gastos.append({
                        FECHA DE EMISIÓN identificacion.get(fecEmi),
                        CÓDIGO DE GENERACIÓN identificacion.get(codigoGeneracion),
                        NOMBRE DEL RECEPTOR receptor.get(nombre)
                    })
                    procesado_exitosamente = True

                # --- VALIDACIÓN 2 ES DEL CLIENTE PERO EL DTE NO ESTÁ CONFIGURADO (Ej. Notas de Crédito 05) ---
                else
                    inconsistencias.append({
                        NOMBRE DEL ARCHIVO filename,
                        MOTIVO DEL RECHAZO DTE Tipo  + str(tipo_dte) +  (Aún no configurado en los libros).,
                        NIT EMISOR emisor.get(nit),
                        NOMBRE EMISOR emisor.get(nombre),
                        NIT RECEPTOR receptor.get(nit) or receptor.get(numDocumento),
                        NOMBRE RECEPTOR receptor.get(nombre)
                    })

                # Contadores
                if procesado_exitosamente == True
                    procesados = procesados + 1
                else
                    no_procesados = no_procesados + 1

            except Exception as e
                no_procesados = no_procesados + 1
                inconsistencias.append({
                    NOMBRE DEL ARCHIVO filename,
                    MOTIVO DEL RECHAZO Error al leer el archivo. ( + str(e) + ),
                    NIT EMISOR NA,
                    NOMBRE EMISOR NA,
                    NIT RECEPTOR NA,
                    NOMBRE RECEPTOR NA
                })

    # 5. Crear el archivo Excel
    if procesados  0 or len(inconsistencias)  0
        output_file = os.path.join(folder_path, Resumen_Libros_IVA.xlsx)
        
        try
            with pd.ExcelWriter(output_file, engine='xlsxwriter') as writer
                if len(compras)  0
                    pd.DataFrame(compras).to_excel(writer, sheet_name=Libro_Compras, index=False)
                if len(ventas_contribuyentes)  0
                    pd.DataFrame(ventas_contribuyentes).to_excel(writer, sheet_name=Ventas_Contribuyentes, index=False)
                if len(ventas_consumidor)  0
                    pd.DataFrame(ventas_consumidor).to_excel(writer, sheet_name=Ventas_Consumidor, index=False)
                if len(anexo_162)  0
                    pd.DataFrame(anexo_162).to_excel(writer, sheet_name=Anexo_162, index=False)
                if len(gastos)  0
                    pd.DataFrame(gastos).to_excel(writer, sheet_name=GASTOS, index=False)
                if len(inconsistencias)  0
                    pd.DataFrame(inconsistencias).to_excel(writer, sheet_name=Inconsistencias, index=False)
                
            mensaje_exito = ¡El proceso ha terminado!nnTotal de archivos JSON encontrados  + str(total_archivos) + nDocumentos exitosos  + str(procesados) + nDocumentos ignoradosInconsistencias  + str(no_procesados) + nnTu archivo de Excel está listo enn + output_file
            messagebox.showinfo(Reporte Final, mensaje_exito)
            
        except PermissionError
            mensaje_error_permiso = ¡Ups! No tengo permiso para guardar el archivo.nnEsto pasa porque el archivo 'Resumen_Libros_IVA.xlsx' está abierto en Excel.nnPor favor, cierra el documento de Excel y vuelve a correr el programa.
            messagebox.showerror(Error de Permiso, mensaje_error_permiso)
        
    else
        mensaje_error = No se generó el Excel porque ningún documento pudo ser procesado.
        messagebox.showwarning(Reporte Final, mensaje_error)

if __name__ == __main__
    procesar_dtes()