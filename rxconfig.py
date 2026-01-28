import reflex as rx

config = rx.Config(
    app_name="codice_fiscale_aggiornato",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ]
)