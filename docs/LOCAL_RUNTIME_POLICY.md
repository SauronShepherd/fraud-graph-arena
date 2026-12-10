# Política de runtime local

El proyecto se ejecuta directamente en el host con los runtimes locales declarados por sus scripts y lockfiles.

Docker está prohibido para desarrollo, pruebas, validación, documentación operativa y automatizaciones locales. No se deben crear, arrancar, inspeccionar ni conservar imágenes, contenedores, archivos de composición, recetas de imagen o comandos asociados.

La única excepción es esta mención normativa, que existe para hacer detectable la prohibición. Cualquier otra referencia debe eliminarse y el validador `scripts/validate_no_container_runtime_refs.py` debe permanecer en PASS.
