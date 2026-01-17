# core/modalidades.py

MODALIDADES = {

    # -----------------------
    # CHANCE 3 CIFRAS
    # -----------------------
    "sinuano_3": {"tipo": "chance", "digitos": 3},
    "caribeña_3": {"tipo": "chance", "digitos": 3},
    "medellin_3": {"tipo": "chance", "digitos": 3},
    "boyaca_3": {"tipo": "chance", "digitos": 3},
    "santander_3": {"tipo": "chance", "digitos": 3},
    "cruz_roja_3": {"tipo": "chance", "digitos": 3},
    "manizales_3": {"tipo": "chance", "digitos": 3},
    "tolima_3": {"tipo": "chance", "digitos": 3},
    "meta_3": {"tipo": "chance", "digitos": 3},
    "risaralda_3": {"tipo": "chance", "digitos": 3},
    "huila_3": {"tipo": "chance", "digitos": 3},

    # -----------------------
    # CHANCE 4 CIFRAS
    # -----------------------
    "sinuano_4": {"tipo": "chance", "digitos": 4},
    "caribeña_4": {"tipo": "chance", "digitos": 4},
    "medellin_4": {"tipo": "chance", "digitos": 4},
    "boyaca_4": {"tipo": "chance", "digitos": 4},
    "santander_4": {"tipo": "chance", "digitos": 4},
    "cruz_roja_4": {"tipo": "chance", "digitos": 4},
    "manizales_4": {"tipo": "chance", "digitos": 4},
    "tolima_4": {"tipo": "chance", "digitos": 4},
    "meta_4": {"tipo": "chance", "digitos": 4},
    "risaralda_4": {"tipo": "chance", "digitos": 4},
    "huila_4": {"tipo": "chance", "digitos": 4},

    # -----------------------
    # BALOTO
    # -----------------------
    "baloto": {
        "tipo": "baloto",
        "numeros": 5,
        "rango": (1, 43),
        "superbalota": (1, 16)
    },

    # -----------------------
    # BALOTO REVANCHA
    # -----------------------
    "baloto_revancha": {
        "tipo": "baloto",
        "numeros": 5,
        "rango": (1, 43),
        "superbalota": (1, 16)
    }
}
