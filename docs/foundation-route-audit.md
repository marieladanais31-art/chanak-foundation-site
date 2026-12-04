# Foundation: auditoría de rutas y código

Los HTML históricos se conservan como fuente de consulta en Git. La publicación sirve solo los archivos generados en `public/`; las rutas heredadas tienen destino explícito.

| Archivo histórico | Ruta pública | Tratamiento |
|---|---|---|
| `about.html` | `/about` | Generada con plantilla común |
| `community-support/spain/index.html` | `/es/projects/tarragona` | Consolidada mediante 301 |
| `contact.html` | `/contact` | Generada con plantilla común |
| `donate.html` | `/donate` | Generada con plantilla común |
| `education-funding/index.html` | `/education-funding` | Generada con plantilla común |
| `education-funding/thank-you/index.html` | `/education-funding` | Consolidada mediante 301 |
| `es/donate/index.html` | `/es/donate` | Generada con plantilla común |
| `es/education-funding/index.html` | `/es/education-funding` | Generada con plantilla común |
| `es/education-funding/thank-you/index.html` | `/es/education-funding` | Consolidada mediante 301 |
| `es/fundadores/index.html` | `/es/about` | Consolidada mediante 301 |
| `es/gracias/index.html` | `/es/gracias` | Generada con plantilla común |
| `es/how-to-open/index.html` | `/es/contact` | Consolidada mediante 301 |
| `es/index.html` | `/es` | Generada con plantilla común |
| `es/microschools-pilot/index.html` | `/es/microschools-pilot` | Generada con plantilla común |
| `es/microschools/florida/index.html` | `/es/microschools-pilot` | Consolidada mediante 301 |
| `es/microschools/fondo/index.html` | `/es/donate` | Consolidada mediante 301 |
| `es/microschools/index.html` | `/es/programs` | Consolidada mediante 301 |
| `es/microschools/laboratorio-stem-rv/index.html` | `/es/microschools-pilot` | Consolidada mediante 301 |
| `es/microschools/panama-san-buenaventura/index.html` | `/es/programs` | Consolidada mediante 301 |
| `es/microschools/tarragona/index.html` | `/es/projects/tarragona` | Consolidada mediante 301 |
| `es/projects/tarragona/index.html` | `/es/projects/tarragona` | Generada con plantilla común |
| `es/suscripcion-confirmada/index.html` | `/es/suscripcion-confirmada` | Generada con plantilla común |
| `evaluacion-diagnostica/index.html` | `/es/contact` | Consolidada mediante 301 |
| `founders/index.html` | `/about` | Consolidada mediante 301 |
| `fr/abonnement-confirme/index.html` | `/fr/abonnement-confirme` | Generada con plantilla común |
| `fr/about/index.html` | `/fr/about` | Generada con plantilla común |
| `fr/contact/index.html` | `/fr/contact` | Generada con plantilla común |
| `fr/donate/index.html` | `/fr/donate` | Generada con plantilla común |
| `fr/how-to-open/index.html` | `/fr/contact` | Consolidada mediante 301 |
| `fr/index.html` | `/fr` | Generada con plantilla común |
| `fr/merci/index.html` | `/fr/merci` | Generada con plantilla común |
| `fr/microschools-pilot/index.html` | `/fr/microschools-pilot` | Generada con plantilla común |
| `fr/privacy/index.html` | `/fr/privacy` | Generada con plantilla común |
| `fr/projects/tarragona/index.html` | `/fr/projects/tarragona` | Generada con plantilla común |
| `fr/transparency/index.html` | `/fr/transparency` | Generada con plantilla común |
| `funders.html` | `/transparency` | Consolidada mediante 301 |
| `how-to-open/index.html` | `/contact` | Consolidada mediante 301 |
| `impact.html` | `/impact` | Generada con plantilla común |
| `index.html` | `/` | Generada con plantilla común |
| `ko/about/index.html` | `/ko/about` | Generada con plantilla común |
| `ko/contact/index.html` | `/ko/contact` | Generada con plantilla común |
| `ko/donate/index.html` | `/ko/donate` | Generada con plantilla común |
| `ko/how-to-open/index.html` | `/ko/contact` | Consolidada mediante 301 |
| `ko/index.html` | `/ko` | Generada con plantilla común |
| `ko/microschools-pilot/index.html` | `/ko/microschools-pilot` | Generada con plantilla común |
| `ko/privacy/index.html` | `/ko/privacy` | Generada con plantilla común |
| `ko/projects/tarragona/index.html` | `/ko/projects/tarragona` | Generada con plantilla común |
| `ko/subscription-confirmed/index.html` | `/ko/subscription-confirmed` | Generada con plantilla común |
| `ko/thank-you/index.html` | `/ko/thank-you` | Generada con plantilla común |
| `ko/transparency/index.html` | `/ko/transparency` | Generada con plantilla común |
| `microschools-pilot/index.html` | `/microschools-pilot` | Generada con plantilla común |
| `microschools/florida/index.html` | `/microschools-pilot` | Consolidada mediante 301 |
| `microschools/fund/index.html` | `/donate` | Consolidada mediante 301 |
| `microschools/guide/index.html` | `/contact` | Consolidada mediante 301 |
| `microschools/index.html` | `/programs` | Consolidada mediante 301 |
| `microschools/panama-san-buenaventura/index.html` | `/programs` | Consolidada mediante 301 |
| `microschools/stem-vr-lab/index.html` | `/microschools-pilot` | Consolidada mediante 301 |
| `microschools/tarragona/index.html` | `/projects/tarragona` | Consolidada mediante 301 |
| `mission.html` | `/mission` | Generada con plantilla común |
| `privacy.html` | `/privacy` | Generada con plantilla común |
| `programs.html` | `/programs` | Generada con plantilla común |
| `projects/tarragona/index.html` | `/projects/tarragona` | Generada con plantilla común |
| `resources/microschools-2025-sector-analysis.html` | `/impact` | Consolidada mediante 301 |
| `scholarships/spain/index.html` | `/es/projects/tarragona` | Consolidada mediante 301 |
| `subscription-confirmed/index.html` | `/subscription-confirmed` | Generada con plantilla común |
| `terminos-de-servicio/index.html` | `/es/terms` | Consolidada mediante 301 |
| `terms.html` | `/terms` | Generada con plantilla común |
| `thank-you.html` | `/thank-you` | Generada con plantilla común |
| `transparencia/index.html` | `/es/transparency` | Consolidada mediante 301 |
| `youth-readiness/index.html` | `/programs` | Consolidada mediante 301 |

## Archivos de implementación

- `scripts/foundation-copy.js`: textos de EN, ES, KO y FR.
- `scripts/build-foundation.js`: plantilla, presupuestos, navegación, pie, formularios, sitemap y robots.
- `assets/foundation.css`: diseño, accesibilidad y adaptación a móvil.
- `assets/foundation.js`: navegación, consentimiento, suscripción y medición validada.
- `api/subscribe.js`, `api/_lib/subscription-token.js`: confirmación Brevo en el idioma elegido y token firmado.
- `api/verify-confirmation.js`: verificación de donación pagada y confirmación de suscripción sin datos personales.
- `vercel.json`: destino público y redirecciones 301/302.
- `.vercelignore` y `.gitignore`: límites entre fuentes, archivos internos y compilación publicada.

## Verificaciones externas pendientes

- Stripe Foundation: titularidad y destinos postpago de los dos Payment Links. Los clics no cuentan como donación.
- Confirmar configuración de la acción de conversiones en Google Ads y el permiso del dominio de envío en Brevo.
- Los requisitos de fundaciones dependen de la convocatoria y de documentación externa a la web.
