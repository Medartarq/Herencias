# Ruta de desarrollo

Cada hito termina con una demostración que podemos revisar juntos. Si una regla cambia al probarla, se actualiza primero su descripción y después la implementación.

| Hito | Trabajo | Criterio de salida |
| --- | --- | --- |
| 0. Diseño y entorno | Revisar las reglas de la primera partida, fijar la referencia de TFT y comprobar Unreal, compilador, SDK y espacio disponible. | Versión de herramientas registrada y reglas del prototipo acordadas. |
| 1. Proyecto base | Crear proyecto C++, mapa de pruebas, cámara y tablero seleccionable. Configurar el control de versiones para código, configuración y recursos. | Compila, abre el mapa y cada casilla se identifica correctamente. |
| 2. Partida local | Banca, tienda, reserva, formación, bot, combate, daño y resultado. | Una persona completa varias partidas. Se verifica que la reserva conserva copias, que las compras inválidas conservan el saldo y que una semilla repetida reproduce el combate. |
| 3. Modo estándar con bots | Ocho participantes, economía completa, progresión, mejoras por copias, emparejamientos, rasgos, PvE, objetos, aumentos y selección compartida. | Una partida completa produce puestos válidos. Se comprueban eliminaciones simultáneas, número impar de participantes y devolución de copias. |
| 4. Primera versión de red | Partida privada con autoridad en servidor, estados privados y reconexión. | Dos clientes completan una partida y se reconectan en preparación y combate. Luego se prueba un lobby de ocho. |
| 5. Primer set e instalador | Finalizar contenido, balance, tutorial y paquete Shipping para Windows. | Instalar, jugar y desinstalar en un equipo de prueba sin Unreal Editor. |

En el hito 2 se puede generar un paquete Development para descubrir temprano problemas de mapas o recursos en el ejecutable. La investigación cultural avanza desde el hito 0, de modo que el primer contenido original pueda incorporarse tan pronto como se pueda probar en partida.

## Primera sesión

1. Abrir el [contrato del prototipo](01-diseno.md#contrato-jugable-del-prototipo) y recorrer una ronda con papel o fichas. Comprar, llenar la banca, desplegar y resolver un combate. Registrar cualquier regla ambigua.
2. Comprobar si el equipo ya tiene Epic Games Launcher, Unreal Engine 5 y herramientas C++ para Windows. Anotar versión del motor, RAM, GPU y espacio libre antes de elegir la instalación.
3. Acordar la versión inicial del motor. En el siguiente hito, crear el proyecto y verificar una compilación antes de implementar reglas.

## Preparación del equipo Windows

La revisión del 12 de noviembre de 2026 encontró Epic Games Launcher y aproximadamente 657 GiB libres en D:. Unreal Engine 5 no apareció en el manifiesto del Launcher ni en las rutas consultadas. Tampoco se detectó una instalación de MSVC x64. El registro solo mostró la versión 10.0.19041.0 de Windows Kits. Queda verificar la GPU y la RAM, ya que la consulta de hardware devolvió acceso denegado.

1. En Epic Games Launcher, abrir **Unreal Engine → Biblioteca**, añadir una versión del motor y elegir la última revisión estable de **5.8** que ofrezca el Launcher. Propuesta de ubicación: `D:\Epic Games\UE_5.8`. Registrar la revisión instalada. [Epic Games, instalación desde el Launcher](https://dev.epicgames.com/documentation/unreal-engine/installing-and-setting-up-a-project)
2. Usar **VS Code** con la extensión **C/C++ de Microsoft**. Instalar las herramientas de compilación de Microsoft con la carga **Desarrollo para el escritorio con C++**, **MSVC x64/x86** y **Windows SDK 10.0.26100** o posterior. Los **Build Tools** se distribuyen por separado del IDE. Microsoft indica que su uso requiere una licencia válida de Visual Studio salvo la excepción que indica para compilar dependencias de código abierto. Visual Studio Community también proporciona el compilador y el SDK para quienes cumplan sus términos. [Epic Games, VS Code para Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-code-for-unreal-engine) · [Microsoft, descargas y condiciones de Build Tools](https://visualstudio.microsoft.com/es/downloads/)
3. Abrir Unreal Editor y crear un proyecto de **Games → Blank → C++**. Usar `Herederos` como nombre técnico provisional y `D:\TFT_Peru` como ubicación. Comprobar que el proyecto quedará en `D:\TFT_Peru\Herederos`. Desactivar el contenido inicial si aparece esa opción.
4. Confirmar que se genere `Herederos.uproject`, que compile el objetivo **Development Editor / Win64** y que abra el mapa vacío. Esa compilación es la primera verificación del hito 1.
5. En **Edit → Editor Preferences → General → Source Code**, elegir **Visual Studio Code** y reiniciar Unreal Editor. Usar **Tools → Refresh Visual Studio Code Project** y abrir el archivo `.code-workspace` generado.
