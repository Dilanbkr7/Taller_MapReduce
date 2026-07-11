# Taller MapReduce: accesos fuera del horario laboral

Este proyecto identifica y cuenta accesos realizados fuera del horario laboral de 08:00:00 a 18:00:00.

## Arquitectura

- 1 servicio preparador divide `entrada.txt` en cuatro partes.
- 4 servicios mapper procesan las partes de forma independiente.
- 1 servicio reducer consolida los resultados.
- Docker Compose controla el orden de ejecución.

## Mejora implementada

Además del conteo solicitado, el sistema:

1. valida registros y guarda errores en `errores.log`;
2. clasifica accesos como `madrugada` o `noche`;
3. genera un resumen global y el usuario con más accesos;
4. crea un CSV para análisis adicional.

## Ejecución

```bash
docker compose down --remove-orphans
docker compose up --build
```

Al finalizar se generan:

- `resultados_finales.txt`
- `detalle_accesos.csv`
- `errores.log`
- archivos parciales en `splits/`

## Ver resultados en Windows CMD

```bat
type resultados_finales.txt
type errores.log
dir splits
```
