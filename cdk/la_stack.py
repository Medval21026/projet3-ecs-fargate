"""
Stack CDK — Projet 3 : application conteneurisée sur ECS Fargate.

Décrit TOUTE l'infrastructure en code (Infrastructure as Code) :
  - VPC avec sous-réseaux publics ET privés (2 zones de disponibilité)
  - Cluster ECS (lancement Fargate)
  - Image Docker construite depuis ../app et poussée automatiquement dans ECR
  - Application Load Balancer (ALB) public
  - Service Fargate avec health check sur /health
  - Auto Scaling basé sur le CPU (2 -> 4 tasks)
  - Logs envoyés dans CloudWatch

Au déploiement, CDK génère un template CloudFormation et crée tout AWS pour nous.
"""

from aws_cdk import (
    Stack,
    Duration,
    CfnOutput,
    aws_ec2 as ec2,
    aws_ecs as ecs,
    aws_ecs_patterns as ecs_patterns,
    aws_logs as logs,
)
from constructs import Construct


class Projet3Stack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # 1) VPC : réseau isolé avec sous-réseaux publics (pour l'ALB) et privés
        #    (pour les tasks Fargate). 1 seul NAT Gateway pour limiter le coût.
        vpc = ec2.Vpc(
            self,
            "FlaskVpc",
            max_azs=2,
            nat_gateways=1,
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="public", subnet_type=ec2.SubnetType.PUBLIC, cidr_mask=24
                ),
                ec2.SubnetConfiguration(
                    name="private",
                    subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS,
                    cidr_mask=24,
                ),
            ],
        )

        # 2) Cluster ECS. Container Insights active les métriques détaillées
        #    (CPU, mémoire) dans CloudWatch.
        cluster = ecs.Cluster(
            self,
            "FlaskCluster",
            vpc=vpc,
            cluster_name="flask-cluster-cdk",
            container_insights_v2=ecs.ContainerInsights.ENABLED,
        )

        # 3) Service Fargate + ALB en un seul construct de haut niveau.
        #    - construit l'image Docker depuis ../app (Dockerfile), la pousse dans ECR
        #    - crée l'ALB public, le target group, le listener
        #    - place les tasks dans les sous-réseaux PRIVÉS
        fargate_service = ecs_patterns.ApplicationLoadBalancedFargateService(
            self,
            "FlaskService",
            cluster=cluster,
            service_name="flask-service-cdk",
            cpu=256,
            memory_limit_mib=512,
            desired_count=2,
            public_load_balancer=True,
            # Bonnes pratiques de déploiement
            min_healthy_percent=50,
            circuit_breaker=ecs.DeploymentCircuitBreaker(rollback=True),
            task_image_options=ecs_patterns.ApplicationLoadBalancedTaskImageOptions(
                image=ecs.ContainerImage.from_asset("../app"),
                container_name="flask-app",
                container_port=5000,
                # Logs de l'application -> CloudWatch
                log_driver=ecs.LogDrivers.aws_logs(
                    stream_prefix="flask",
                    log_retention=logs.RetentionDays.ONE_WEEK,
                ),
            ),
        )

        # 4) Health check de l'ALB sur la route /health de l'app
        fargate_service.target_group.configure_health_check(
            path="/health",
            healthy_http_codes="200",
            interval=Duration.seconds(30),
            healthy_threshold_count=2,
            unhealthy_threshold_count=3,
        )

        # 5) Auto Scaling : entre 2 et 4 tasks, déclenché à 50 % de CPU moyen
        scaling = fargate_service.service.auto_scale_task_count(
            min_capacity=2,
            max_capacity=4,
        )
        scaling.scale_on_cpu_utilization(
            "CpuScaling",
            target_utilization_percent=50,
            scale_in_cooldown=Duration.seconds(60),
            scale_out_cooldown=Duration.seconds(60),
        )

        # 6) Affiche l'URL publique de l'app à la fin du déploiement
        CfnOutput(
            self,
            "AppUrl",
            value=f"http://{fargate_service.load_balancer.load_balancer_dns_name}",
            description="URL publique de l'application (endpoint ALB)",
        )
