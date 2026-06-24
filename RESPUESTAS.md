# Prueba Técnica - Expreso Andino

## BLOQUE TÉCNICO

### 1. Consumo de la API desde React (Interfaz para Operario Andino)

Para completar el diseño de la API del punto 1, el operario interactúa con esta interfaz en un frontend desarrollado en React. 
Para consumirla, se diseña una capa de abstracción utilizando **Custom Hooks**. Esto aísla la carga de datos de la interfaz visual.

```javascript
// Ejemplo de Abstracción en React: hooks/useShipments.js
import { useState, useEffect } from 'react';
import axios from 'axios';

export const useShipments = () => {
    const [shipments, setShipments] = useState([]);
    const [loading, setLoading] = useState(false);

    // 1. Obtener la lista de envíos
    const fetchShipments = async () => {
        setLoading(true);
        const { data } = await axios.get('/api/shipments');
        setShipments(data);
        setLoading(false);
    };

    // 2. Transición del ciclo de vida (El operario marca "En Tránsito" o "Entregado")
    const updateStatus = async (id, newStatus) => {
        await axios.put(`/api/shipments/${id}/status`, { status: newStatus });
        await fetchShipments(); // Refrescar tabla tras éxito
    };

    useEffect(() => { fetchShipments(); }, []);

    return { shipments, loading, updateStatus };
};
```
_**Justificación:** Un componente `OperatorDashboard.jsx` simplemente importaría `const { shipments, updateStatus } = useShipments()` y pintaría la tabla, manteniendo el código limpio de Fetch/Errores._

---

### 2. Consumo de API de Rastreo en React y Flutter y justificación de arquitectura

**¿Cómo se consumió la API?**
Para un sistema de alta criticidad como envíos (seguimiento en tiempo real), la API de "Tracking" debe manejarse distinto en la Web (React) y Móvil (Flutter):

*   **En React:** Se consume mediante la capa de servicios (`trackingService.js`) usando adaptadores como `Axios`, combinando esta capa con `React Query (TanStack Query)`. 
*   **En Flutter:** Se estructura montando una capa de **Repository Pattern**. Se usa `Dio` para las peticiones de red y la inyección de la respuesta en la interfaz se gestiona de forma reactiva con un Localizador de Estados como `Bloc` o `Riverpod`.

**¿Por qué se hizo así?**
1.  **React Query (React):** La API de rastreo a menudo sufre de consultas repetitivas (el usuario actualiza compulsivamente para ver dónde está su paquete). React Query aplica una capa de *Caché automática*, previniendo saturar la API con llamadas idénticas de un solo usuario en 10 segundos de diferencia.
2.  **Patrón Repository (Flutter):** Al usar Clean Architecture en móvil, el Repository abstrae cómo se sacan los datos. Si mañana la app en Flutter es "Offline" porque el repartidor se queda sin señal, el Repository automáticamente devuelve la posición "cacheadaza en SQL Lite nativo" sin colapsar las pantallas por "Error de Red".

---

### 3. Diseño de Infraestructura para 50,000 órdenes diarias (Google Cloud Platform)

Soportar picos de alto tráfico (especialmente clientes consultando repetidamente el "Tracking" de su paquete) requiere una arquitectura basada en escalamiento horizontal y caché. Usando **Google Cloud Platform (GCP)** y emulando el comportamiento de nuestro **Docker** local, el diseño recomendado es:

1.  **Google Cloud Run (Backend API)**:
    *   Al estar nuestro código de FastNest 100% Dockerizado y sin estado (Stateless), **Cloud Run** es la opción nativa.
    *   En horas punta, esta plataforma Serverless instanciará automáticamente réplicas de los contenedores para manejar el pico de tráfico de los operarios y clientes, y bajará a cero instancias (escala a 0) en horas muertas, optimizando fuertemente los costos operativos.
2.  **Google Cloud SQL (Postgres en HA)**:
    *   Implementaremos la base de datos con **Réplicas de Lectura (Read Replicas)**. De esta forma, las lecturas pesadas (personas que consultan su guía y el tablero analítico) irán a las réplicas, dejando el nodo Maestro totalmente libre y rápido para que los operarios registren y avancen los 50,000 envíos sin "cuellos de botella" por bloqueo en las transacciones de escritura.
---

## BLOQUE ESTRATÉGICO

### 1. Roadmap Tecnológico (Próximos 12 - 24 meses para Expreso Andino)

Para garantizar que la tecnología soporte el crecimiento del negocio logístico de Expreso Andino, el roadmap se dividirá en tres fases claras (Estabilización, Expansión, Innovación Inteligente):

*   **Meses 0 - 6 (Estabilización y MVP):**
    *   **Backend:** Despliegue de la API (FastNest) en GCP Cloud Run con CI/CD automatizado vía GitHub Actions (cero caídas en despliegues).
    *   **Operativa:** Cierre del Dashboard en React para centralizar a los operarios.
    *   **Observabilidad:** Implementación de Datadog o Sentry para tener visibilidad absoluta de errores.
*   **Meses 6 - 12 (Expansión y Real-Time):**
    *   **Producto:** Lanzamiento de las Apps Móviles en **Flutter** para Repartidores (actualización de estados con geolocalización) y para Clientes (rastreo).
    *   **Tecnología:** Implementación de WebSockets paralelos a la API REST para el "Tracking" en vivo (tipo Uber) en lugar de recargar la página.
*   **Meses 12 - 24 (Data, Machine Learning e Integraciones B2B):**
    *   **Logística Inteligente:** Consolidar datos en BigQuery para machine learning: Algoritmos de optimización de rutas (Traveling Salesman Problem) para ahorrar gasolina y tiempos.
    *   **B2B:** Apertura de APIs públicas seguras para integrarnos automáticamente con E-commerces externos (Shopify, VTEX).

### 2. Estructuración y Escalabilidad del Equipo de Desarrollo

A medida que pasemos de 50,000 a 200,000 órdenes diarias, organizar el equipo por "Jerarquías Técnicas" (área de Frontends separados de Backends) ralentiza la entrega. 
Propondría escalar utilizando un **Modelo de Escuadrones Verticales Orientados al Negocio (Squads Cross-funcionales)**:

1.  **Squad de Recolección (First Mile):** 1 Backend, 1 Frontend (React), 1 QA, 1 Product Manager dedicados a las Bodegas.
2.  **Squad de Entregas (Last Mile):** 1 Backend, 1 Dev Mobile (Flutter), 1 QA. Orientado a repartidores y el usuario final.
3.  **Squad de Plataforma (DevOps/SRE):** Encargados de mantener GCP, Docker y la CI/CD rápida. Ellos le dan "herramientas" a los otros squads para desplegar fácil.

*¿Cómo evitar el caos?* A través de "Guilds" o Capítulos técnicos: Los desarrolladores Backend de todos los squads se reúnen cada viernes para alinear arquitecturas compartidas (como nuestro FastNest).

### 3. Estrategia para Gestionar Fallas Críticas en Producción

Ante una falla crítica (Ej. Operarios tirando error 500 al guardar un paquete), la estrategia es de 3 ejes: **Prevención, Reacción y Post-Mortem**.

*   **1. Reacción Inmediata (Contención):**
    *   Sistemas PagerDuty conectados a Sentry o Logs de GCP que llamen automáticamente al celular del Tech Lead de guardia en menos de 1 minuto.
    *   Uso de *Feature Flags* para poder apagar módulos dañados en vivo, permitiendo que el sistema siga operando en modo degradado (Gracesful Degradation) sin desconectar la app completa.
*   **2. Rol de *Incident Commander* durante la crisis:**
    *   Una única persona designada organiza la llamada y evita que todos hablen a la vez; centralizando la comunicación al negocio (marketing/ventas) mientras el resto audita la base de datos o el código.
*   **3. Prevención y Post-Mortem (Blameless):**
    *   Tras resolver la urgencia, en menos de 48 horas se redacta un documento "Sin Culpables" identificando qué falló sistémicamente e integrando Pruebas Unitarias o E2E para evitar que ESE error u omisión vuelva a surgir. 

### 4. Métricas Clave (KPIs) para evaluar el éxito tecnológico

Para saber si el área técnica le está sirviendo de verdad a Expreso Andino, no mediremos "líneas de código", sino métricas DORA y del Negocio:

1.  **Métricas de Rendimiento del Sistema (SLA/SLO):**
    *   *Uptime (Disponibilidad):* 99.9% mínimo de estabilidad en la API de entregas y seguimiento.
    *   *Latency (Latencia de API):* < 200ms en el Point 95 (P95) para el Front-end React.
2.  **Métricas de Efectividad del Equipo (Metodología DORA):**
    *   *Deployment Frecuency:* ¿Cuántas veces desplegamos sin miedo? (Objetivo: Varias veces al día).
    *   *Mean Time to Recovery (MTTR):* Tiempo promedio en recuperarnos cuando rompemos producción.
3.  **Métricas Cruzadas Tecnología-Negocio:**
    *   *Crash-free Sessions:* En Flutter, 99.5% de usuarios rastreando envíos sin que la app se les cierre sola.
    *   *Reducción de Contacto (Support Tickets):* Si la interfaz UX y la API de rastreo son en tiempo real y claras, las llamadas de clientes exigiendo "¿Dónde está mi paquete?" bajarán estadísticamente.

---

### 5. PROPUESTA DE ACELERACIÓN TECNOLÓGICA: Integración con Enatega

Durante el análisis estratégico se identificó una gran oportunidad de aceleración: adoptar como base **Enatega** (plataforma open-source de delivery hiperlocal). Expreso Andino ahorraría cientos de horas y reduciría su "Time-to-Market" dramáticamente.

**¿Qué es Enatega y qué resuelve para Andino (Out-of-the-Box)?**
1.  **DeliverXpress Rider (App del Repartidor):** Rutas GPS nativas, actualizaciones de la recolección o estado y manejo de tareas en la calle; encaja perfecto en el flujo de Entregas (Last Mile).
2.  **DeliverXpress Customer (App del Cliente):** Tracking en tiempo real en celular para los usuarios destinatarios (Android/iOS).
3.  **DeliverXpress Admin (Web Dashboard):** Interfaz robusta preconfigurada donde nuestros operarios pueden despachar directamente asignaciones e inspeccionar la analítica.
4.  **Backend GraphQL Server:** Escalabilidad comprobada que puede sustituir o envolver nuestro FastNest.

**Impacto para Expreso Andino:**
*   **Velocidad vs Desarrollo Propio:** Desarrollar el ecosistema (Repartidor + Tracking Cliente + Admin) desde cero tardaría hasta un año de ingeniería conjunta. Enatega facilita una **base preexistente robusta** (gestión de mapa, GPS, logins) que acelera radicalmente el "Time-to-Market". Aunque requerirá tiempo de adaptaciones o integración al backend, elimina la pesadilla sistémica de desarrollar "Greenfield", ahorrando mucha fricción.
*   **Ownership y Ahorro:** Enatega tiene un modelo de adquisición "Pay Once". Andino recibe **el código fuente completo**. Nadie toma una comisión de los envíos que hacemos, podemos alojar todo el código en nuestra infraestructura (ej: GCP) bajo nuestras reglas, sin exponernos a SaaS que restrinjan licencias en el futuro.
*   **Enfoque de Negocio:** El equipo Squad de Andino puede dejar de reinventar "la rueda" de un sistema de tracking genérico, y comenzar a automatizar lo valioso (algoritmos logísticos en BigQuery y B2B) más rápido.
