#!/usr/bin/env python3
"""Point d'entrée de l'application CDK."""

import aws_cdk as cdk

from la_stack import Projet3Stack

app = cdk.App()

Projet3Stack(
    app,
    "Projet3EcsFargate",
    # Compte + région ciblés (eu-west-3 = Paris)
    env=cdk.Environment(account="242198490044", region="eu-west-3"),
    description="Projet 3 - Application Flask conteneurisee sur ECS Fargate (CDK)",
)

# Étiquetage global : ces tags sont appliqués à TOUTES les ressources créées
# (critère de la grille : ressources étiquetées avec les métadonnées appropriées)
cdk.Tags.of(app).add("Project", "Projet3-ECS-Fargate")
cdk.Tags.of(app).add("Owner", "21026")
cdk.Tags.of(app).add("Environment", "Demo")
cdk.Tags.of(app).add("ManagedBy", "AWS-CDK")

app.synth()
