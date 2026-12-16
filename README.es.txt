Supervisa tus microinversores Hoymiles en tu red local — sin cuenta en la nube y sin depender de Internet.

La app se conecta directamente a la DTU de Hoymiles en el puerto TCP 10081, con la biblioteca de código abierto hoymiles-wifi, y la lee cada 60 segundos (ajustable, mínimo 35 s).

HARDWARE COMPATIBLE
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (cifrada) y DTU-W100
- Microinversores de la serie HMS conectados a una de estas DTU
- Inversores híbridos (HYT / HYS): experimental
- No compatible: la pasarela HiOne / DTS-WL-G3 (sin protocolo local)

DATOS DISPONIBLES
- Potencia, tensión, corriente, frecuencia AC y temperatura
- Potencia, tensión y corriente por panel, con energía diaria por panel opcional
- Energía diaria y total
- Relación de potencia (%) opcional a partir de una potencia nominal
- Estado de carga y potencia de la batería (sistemas híbridos)
- Avisos de hoy: cuántos avisos ha registrado hoy el inversor

HOMEY ENERGY
La energía total alimenta Homey Energy como producción solar y nunca baja por una lectura errónea de la DTU.

FLOWS
Disparadores para el inicio/fin de la producción solar, datos diarios actualizados, datos del inversor actualizados y un panel que dejó de producir, además de una condición para la producción activa.

CONFIGURACIÓN
1. Añade un dispositivo nuevo y elige Hoymiles DTU
2. Escribe la dirección IP de la DTU o deja que la app busque en tu red
3. El número de paneles, el tipo de inversor y el cifrado se detectan automáticamente

REQUISITOS
- Homey Pro (firmware 13.0 o posterior)
- DTU de Hoymiles en la misma red local, puerto TCP 10081 accesible desde Homey
- Se recomienda una dirección IP fija para la DTU (estática o reservada en el DHCP)

Sin relación con Hoymiles. Basado en hoymiles-wifi (licencia MIT).
