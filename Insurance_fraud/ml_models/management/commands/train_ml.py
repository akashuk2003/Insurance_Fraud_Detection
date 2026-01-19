"""
Django Management Command to train ML models

Usage: python manage.py train_ml
"""

import os
import sys
from django.core.management.base import BaseCommand
from ml_models.dataset_generator import FraudDatasetGenerator
from ml_models.train_models import FraudModelTrainer
from analytics.models import MLModel
from datetime import date


class Command(BaseCommand):
    help = 'Generate dataset and train fraud detection ML models'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--skip-dataset',
            action='store_true',
            help='Skip dataset generation (use existing dataset)',
        )
        parser.add_argument(
            '--samples',
            type=int,
            default=2000,
            help='Number of samples to generate (default: 2000)',
        )
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting ML model training pipeline...'))
        
        # Generate dataset
        if not options['skip_dataset']:
            self.stdout.write('Generating synthetic dataset with realistic noise...')
            # noise_level=0.25 creates overlap between classes for ~87-92% accuracy
            generator = FraudDatasetGenerator(n_samples=options['samples'], fraud_ratio=0.18, noise_level=0.25)
            generator.generate_dataset()
            self.stdout.write(self.style.SUCCESS('Dataset generated with realistic noise!'))
        else:
            self.stdout.write('Using existing dataset...')
        
        # Train models
        self.stdout.write('Training models...')
        trainer = FraudModelTrainer()
        trainer.train_all_models()
        
        # Save model metadata to database
        self.stdout.write('Saving model metadata to database...')
        
        for model_name, metrics in trainer.results.items():
            model_type_map = {
                'Logistic Regression': 'LOGISTIC_REGRESSION',
                'Random Forest': 'RANDOM_FOREST',
                'XGBoost': 'XGBOOST'
            }
            
            model_type = model_type_map.get(model_name)
            if not model_type:
                continue
            
            model_file = f"ml_models/saved_models/{model_name.lower().replace(' ', '_')}.pkl"
            
            # Update or create model record
            ml_model, created = MLModel.objects.update_or_create(
                model_name=model_type,
                defaults={
                    'version': '1.0',
                    'accuracy': metrics['accuracy'],
                    'precision': metrics['precision'],
                    'recall': metrics['recall'],
                    'f1_score': metrics['f1_score'],
                    'model_file_path': model_file,
                    'is_active': True,
                    'training_samples': options['samples'],
                    'feature_count': 15,
                    'notes': f"ROC AUC: {metrics['roc_auc']:.4f}"
                }
            )
            
            action = "Created" if created else "Updated"
            self.stdout.write(self.style.SUCCESS(f"{action} {model_name} in database"))
        
        self.stdout.write(self.style.SUCCESS('\n=== Training Complete! ==='))
        self.stdout.write('Models saved to: ml_models/saved_models/')
        self.stdout.write('Use these models for fraud prediction.')
