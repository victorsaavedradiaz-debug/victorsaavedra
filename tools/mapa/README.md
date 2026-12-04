# Mapa de visitas de la web

Esta rama no despliega la web. La prueba genera una vista descargable con datos ficticios. El bloque «Lectores en el mundo» se inserta en la **copia generada** de la portada, entre Trayectoria y Contacto. El HTML original y su medición no se modifican.

GitHub Actions está preparado para consultar, con un secreto de solo lectura, los dos recursos agregados de ubicaciones de GoatCounter. El resultado público solo contiene los códigos de país y estado, las fechas y la indicación de si hay estados no identificados. No publica cifras ni credenciales. Si falla la consulta semanal se conserva la web publicada; si falla al publicar una edición normal, se reutiliza el último corte válido si ya existe.

## Solo después de que Víctor apruebe publicar

1. Crear una clave de GoatCounter con **Read statistics**, limitada a su sitio. Guardarla directamente en GitHub como secreto GOATCOUNTER_MAP_READ. No pegarla en el chat ni en archivos.
2. Confirmar el origen de despliegue actual y, si procede, cambiar **Settings → Pages → Source** a **GitHub Actions**. La rama de prueba no necesita ese cambio.
3. Tras aprobar el cambio, incorporarlo a main, crear la variable MAPA_VISITAS_PUBLICO igual a true y lanzar una primera ejecución manual. El trabajo de producción no se ejecuta en otras ramas. Comprobar la portada, el mapa, el dominio y que el primer corte público es real y no el ficticio.
4. Si el repositorio público queda inactivo, comprobar que GitHub no haya pausado la programación tras 60 días. Los viernes se actualiza sin necesidad del ordenador de Víctor.

Para desactivar los nuevos despliegues del flujo, retirar la variable: el último despliegue permanece disponible. No se toca el sitio actual si no se autoriza el paso a producción.
