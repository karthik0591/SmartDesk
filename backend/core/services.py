from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .models import Ticket

class TicketSimilarityService:
    @staticmethod
    def get_similar_tickets(target_ticket, top_n=3, threshold=0.15):
        """
        Finds similar historical resolved tickets using TF-IDF and Cosine Similarity.
        """
        # Fetch resolved/closed tickets that have a resolution, excluding the target ticket itself
        historical_tickets = Ticket.objects.filter(
            status__in=['resolved', 'closed'],
            resolution__isnull=False
        ).exclude(id=target_ticket.id)
        
        if not historical_tickets.exists():
            return []
            
        ticket_list = list(historical_tickets)
        
        # Prepare text corpus
        corpus = [f"{t.title} {t.description}" for t in ticket_list]
        target_text = f"{target_ticket.title} {target_ticket.description}"
        
        corpus.append(target_text)
        
        # Vectorize
        vectorizer = TfidfVectorizer(stop_words='english')
        try:
            tfidf_matrix = vectorizer.fit_transform(corpus)
        except ValueError:
            # Vocabulary empty (e.g. all stop words)
            return []
            
        # Calculate similarity (target is the last row)
        cosine_sim = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1]).flatten()
        
        # Get top matches above threshold
        similar_tickets = []
        for idx in cosine_sim.argsort()[::-1]:
            score = cosine_sim[idx]
            if score >= threshold:
                similar_tickets.append({
                    'ticket': ticket_list[idx],
                    'similarity_score': float(score),
                    'resolution_notes': ticket_list[idx].resolution.resolution_notes
                })
                if len(similar_tickets) == top_n:
                    break
            else:
                break
                
        return similar_tickets
