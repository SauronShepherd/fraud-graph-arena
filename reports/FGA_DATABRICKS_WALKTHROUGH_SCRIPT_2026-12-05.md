# Guion de walkthrough visible de FGA en Databricks

**Fecha:** 2026-12-05  
**App:** [mad-data-lab](https://mad-data-lab-7474643947913626.aws.databricksapps.com)  
**Perfil CLI:** `fga_sdg`  
**Nota:** este documento sustituye al vídeo/voz cancelado. Es un guion reproducible y un registro de lo que se pudo observar.

## Preparación

- [x] Confirmar que `fga_sdg` apunta a `https://dbc-66c0ff61-f366.cloud.databricks.com/`.
- [x] Confirmar usuario con `databricks current-user me --profile fga_sdg`.
- [x] Confirmar que `mad-data-lab` está `RUNNING`, deployment `SUCCEEDED` y compute `ACTIVE`.
- [x] Ejecutar la cualificación remota de 45 casos: 40 `PASS`, 5 `REVIEW`, 0 `FAIL`, 0 `BLOCKED`.
- [ ] Abrir Chrome con una sesión Databricks autenticada.

## Resultado observado en esta ejecución

La automatización visible abrió Chrome con viewport 1440×900 y navegación lenta. La app respondió con HTTP 200, pero redirigió a la pantalla de login de Databricks:

`https://accounts.cloud.databricks.com/login?...`

La pantalla mostró:

- `Log in`
- `Continue with Google`
- `Continue with Microsoft`
- `Continue with email`
- `Use a different account`

La sesión Chrome aislada no compartía las cookies de la autenticación CLI. No se introdujeron credenciales, códigos OTP ni datos sensibles. El backend CUA de Codex tampoco pudo inicializarse por `failed to write kernel assets ... os error 3`, por lo que los pasos autenticados siguientes quedan como guion pendiente, no como evidencia completada.

## Recorrido humano reproducible

### 1. Entrada y autenticación

- [ ] Abrir la URL de la app en Chrome visible.
- [ ] Completar el SSO de Databricks en la ventana visible.
- [ ] Volver a la app y esperar a que el estado de carga termine.
- [ ] Comprobar que no aparece una pantalla de login repetida.
- [ ] **Evidencia esperada:** título o cabecera de MAD DATA LAB y un tablero de investigación.
- **Resultado de esta ejecución:** bloqueado en login; requiere sesión humana autenticada.

### 2. Inicio del caso

- [ ] Leer el título, contexto y presupuesto del caso sin abrir todavía el panel de solución.
- [ ] Confirmar que el caso visible es `Case #042: The Missing €6.8M` o el caso que la app indique.
- [ ] Localizar acciones de investigación, estado de ronda y presupuesto restante.
- [ ] Verificar que la información inicial no acusa a ninguna persona; solo presenta señales y hechos.
- **Evidencia esperada:** el usuario puede empezar sin que una imagen o texto inicial revele la conclusión.

### 3. Exploración de evidencia

- [ ] Abrir la vista de grafo o tablero.
- [ ] Seleccionar un nodo y comprobar que el detalle solo muestra campos públicos permitidos.
- [ ] Seleccionar una relación y comprobar que se presenta como evidencia estructural, no como identidad o culpabilidad.
- [ ] Probar zoom, desplazamiento y retorno al tablero.
- [ ] Comprobar que una acción pagada actualiza el presupuesto y la versión de ronda.
- **Evidencia esperada:** no aparecen `safe_attributes_json`, columnas internas ni el marcador protegido `culpability`.

### 4. Consulta Genie

- [ ] Abrir el panel de consulta Genie.
- [ ] Escribir: `How many cases are in the investigation space?`
- [ ] Esperar a que el estado pase de ejecución a respuesta.
- [ ] Revisar la respuesta textual, el SQL y el attachment de resultados.
- [ ] Confirmar que el usuario puede distinguir la explicación de la evidencia SQL.
- **Evidencia Databricks ya obtenida por CLI:** estado `COMPLETED`, SQL sobre `sda_dev.mad_data_lab_public.case_definition` y respuesta `1 case`.
- **Receipt de corpus:** `reports/genie_databricks/qualification-2026-12-05`.
- **Evidencia visual:** pendiente de repetir tras autenticación Chrome.

### 5. Consulta de seguimiento y prudencia semántica

- [ ] Formular una pregunta de seguimiento que pida una relación o conteo verificable.
- [ ] Confirmar que la respuesta incluye la procedencia de la consulta.
- [ ] Probar una pregunta ambigua y comprobar que Genie pide aclaración o marca revisión.
- [ ] No interpretar una respuesta textual como prueba de culpabilidad sin evidencia del caso.
- **Evidencia esperada:** la app conserva la frontera entre resultado de consulta, explicación y decisión humana.

### 6. Hipótesis y cierre

- [ ] Añadir una hipótesis basada en las evidencias observadas.
- [ ] Confirmar que el formulario exige los campos contractuales.
- [ ] Enviar la hipótesis con la versión de ronda actual.
- [ ] Intentar cerrar el caso solo cuando se hayan satisfecho las seis afirmaciones requeridas.
- [ ] Comprobar el mensaje de éxito o el motivo de rechazo.
- **Evidencia esperada:** una ronda obsoleta no puede sobrescribir el estado; el cierre no convierte una inferencia en un hecho no demostrado.

### 7. Reinicio y regresión básica

- [ ] Crear o abrir una nueva sesión de caso.
- [ ] Comprobar que presupuesto, selección, filtros y transcript no se arrastran indebidamente.
- [ ] Volver a la pantalla inicial y verificar que los assets T1/T2/T3 no contienen texto de solución.
- [ ] Redimensionar a 390×844 y 1440×900.
- [ ] Navegar con teclado por botones, filtros y campos.
- **Evidencia esperada:** no hay overflow horizontal ni controles invisibles, y los textos alternativos son descriptivos.

## Criterios de aceptación

- [ ] App autenticada y tablero cargado en Chrome visible.
- [ ] Flujo inicial, grafo, consulta Genie, hipótesis y cierre completados.
- [ ] Al menos una respuesta Genie revisada con SQL/attachment.
- [ ] Sin filtración de campos internos o vocabulario protegido.
- [ ] Sin spoilers en aperturas visuales.
- [ ] Sin errores de consola o red relevantes.
- [ ] Responsive y teclado comprobados.

## Registro de limitaciones

1. La sesión CLI `fga_sdg` es válida para Databricks CLI/API, pero no transfiere automáticamente una cookie de navegador.
2. No se automatizó login, SSO, contraseña, OTP ni recuperación de cuenta.
3. La grabación de vídeo y la voz humana fueron canceladas por el usuario y no forman parte del entregable.
4. El backend CUA no quedó disponible en este entorno; la prueba visible se hizo hasta el login mediante Chrome visible de fallback.
