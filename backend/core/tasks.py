import os
import joblib
from celery import shared_task
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

@shared_task
def classify_ticket_task(ticket_id):
    from core.models import Ticket
    
    try:
        ticket = Ticket.objects.get(id=ticket_id)
    except Ticket.DoesNotExist:
        logger.error(f"Ticket {ticket_id} not found.")
        return
        
    ml_dir = os.path.join(settings.BASE_DIR, 'ml_models')
    cat_model_path = os.path.join(ml_dir, 'category_model.joblib')
    pri_model_path = os.path.join(ml_dir, 'priority_model.joblib')
    
    if not os.path.exists(cat_model_path) or not os.path.exists(pri_model_path):
        logger.error("ML models not found. Run 'python manage.py train_ml_model' first.")
        return
        
    try:
        cat_model = joblib.load(cat_model_path)
        pri_model = joblib.load(pri_model_path)
        
        text = f"{ticket.title} {ticket.description}"
        
        predicted_category = cat_model.predict([text])[0]
        predicted_priority = pri_model.predict([text])[0]
        
        # Get probability/confidence for the predicted category
        cat_probs = cat_model.predict_proba([text])[0]
        cat_classes = cat_model.classes_
        confidence = max(cat_probs)
        
        ticket.predicted_category = predicted_category
        ticket.predicted_priority = predicted_priority
        ticket.prediction_confidence = float(confidence)
        
        # Optionally, auto-assign the category if we are very confident
        if confidence > 0.8:
            from core.models import Category
            try:
                cat_obj = Category.objects.get(name=predicted_category)
                if not ticket.category:
                    ticket.category = cat_obj
            except Category.DoesNotExist:
                pass
                
        ticket.save()
        logger.info(f"Ticket {ticket_id} classified: {predicted_category} ({confidence:.2f}), {predicted_priority}")
        
    except Exception as e:
        logger.error(f"Error classifying ticket {ticket_id}: {e}")

@shared_task
def check_sla_breaches_task():
    from core.models import Ticket, SLA, SLABreachLog
    from django.utils import timezone
    from datetime import timedelta
    
    # We only care about unresolved tickets
    open_tickets = Ticket.objects.exclude(status__in=['resolved', 'closed'])
    
    slas = {sla.priority: sla for sla in SLA.objects.all()}
    
    now = timezone.now()
    new_breaches = 0
    
    for ticket in open_tickets:
        sla = slas.get(ticket.priority)
        if not sla:
            continue
            
        # Check Response SLA (has it been assigned or responded to?)
        # For simplicity, we define response breach as "not assigned within response_time"
        if not ticket.assigned_to:
            expected_response = ticket.created_at + timedelta(hours=sla.response_time_hours)
            if now > expected_response:
                breach, created = SLABreachLog.objects.get_or_create(
                    ticket=ticket,
                    sla=sla,
                    breach_type='response',
                    defaults={'expected_by': expected_response}
                )
                if created:
                    new_breaches += 1
                    
        # Check Resolution SLA
        expected_resolution = ticket.created_at + timedelta(hours=sla.resolution_time_hours)
        if now > expected_resolution:
            breach, created = SLABreachLog.objects.get_or_create(
                ticket=ticket,
                sla=sla,
                breach_type='resolution',
                defaults={'expected_by': expected_resolution}
            )
            if created:
                new_breaches += 1
                
    if new_breaches > 0:
        logger.info(f"Logged {new_breaches} new SLA breaches.")

