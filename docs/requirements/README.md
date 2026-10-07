# Índice de Requisitos del Sistema (Requirements Index)
*Arquitectura Documental y Trazabilidad Jerárquica (Flow-Down)*

---

## 1. Propósito de la Documentación de Requisitos
Este directorio contiene la especificación contractual del sistema bajo los principios de la **ingeniería de sistemas clásica**, el control de calidad industrial y la trazabilidad descendente (*Top-Down Flow-Down*). La documentación está estructurada de manera estrictamente jerárquica para aislar los requisitos macroscópicos de caja negra de las especificaciones de comportamiento e implementación procedimental.

---

## 2. Jerarquía y Estructura de Requisitos

La arquitectura documental de requisitos se divide en niveles de abstracción interconectados mediante índices locales por subsistema:

```text
requirements/
├── SRS-00-system.md                    # Nivel 0: SRS Global (Caja Negra)
└── subsystems/                         # Desglose Jerárquico por Subsistemas
    ├── behavior/                       # Nivel 1: Capa de Control Secuencial
    │   └── README.md                   # Índice local de Sub-GRAFCETs (Agrupa múltiples SSRS)
    └── implementation/                 # Nivel 2: Capa de Procedimientos Atómicos
        └── README.md                   # Índice local de Acciones/Implementación (Agrupa múltiples SSRS)
```

### Navegación por Ramas y Niveles:

1. **[Nivel 0 - SRS Global (`SRS-00-system.md`)](./SRS-00-system.md)**: 
   Especificación principal de caja negra que define los límites macroscópicos, entorno operativo, rendimiento y normativas del sistema completo.
2. **[Nivel 1 - Rama de Comportamiento (`subsystems/behavior/`)](./subsystems/behavior/)**: 
   Accede al índice local que agrupa y gestiona los múltiples **SSRS de Sub-GRAFCETs** (lógica de control secuencial).
3. **[Nivel 2 - Rama de Implementación (`subsystems/implementation/`)](./subsystems/implementation/)**: 
   Accede al índice local que agrupa y gestiona los múltiples **SSRS de Procedimientos y Acciones** (diagramas de flujo de bajo nivel).

---

## 3. Metodología de Trazabilidad
Para garantizar que ningún elemento de diseño o diagrama exista sin justificación contractual, toda la arquitectura de requisitos se conecta mediante la **Matriz de Trazabilidad de Requisitos (RTM)**, albergada en el directorio externo [`../traceability/](../traceability/)`. 

La regla de oro de la trazabilidad en este proyecto es bidireccional y estricta:
* **Hacia abajo**: Todo requisito de nivel superior (`SRS-*`) debe estar desglosado en uno o varios requisitos de subsistema (`SSRS-*`).
* **Hacia arriba**: Todo diagrama de comportamiento o procedimiento de implementación debe estar justificado por un requisito contractual indexado en esta jerarquía.
