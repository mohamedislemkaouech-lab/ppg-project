import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .models import ChatMessage, FAQ
from services.models import Service, Category


def get_chatbot_response(user_message):
    message_lower = user_message.lower().strip()

    faqs = FAQ.objects.filter(is_active=True)
    for faq in faqs:
        keywords = [kw.strip().lower() for kw in faq.keywords.split(',')]
        if any(keyword in message_lower for keyword in keywords):
            return faq.answer

    greetings = ['bonjour', 'salut', 'hello', 'hi', 'hey', 'bonsoir', 'coucou']
    if any(g in message_lower for g in greetings):
        return ("Bonjour ! Bienvenue sur notre plateforme de services à domicile. "
                "Je peux vous aider à :\n"
                "- Trouver un prestataire\n"
                "- Comprendre comment réserver\n"
                "- Répondre à vos questions\n\n"
                "Que souhaitez-vous faire ?")

    search_keywords = ['cherche', 'recherche', 'besoin', 'trouver', 'trouve']
    if any(kw in message_lower for kw in search_keywords):
        categories = Category.objects.all()
        category_names = [cat.name for cat in categories]
        for cat in categories:
            if cat.name.lower() in message_lower:
                services = Service.objects.filter(category=cat, is_active=True)[:5]
                if services:
                    result = f"Voici les services disponibles en {cat.name} :\n\n"
                    for s in services:
                        result += f"- {s.title} par {s.provider.get_full_name()} ({s.city}) - {s.price} DT/{s.get_price_unit_display()}\n"
                    result += "\nCliquez sur un service pour voir les détails et réserver."
                    return result
                else:
                    return f"Désolé, aucun service de {cat.name} n'est disponible pour le moment."

        return ("Je peux vous aider à trouver un prestataire ! "
                f"Voici les catégories disponibles :\n\n"
                + "\n".join([f"- {name}" for name in category_names]) +
                "\n\nQuel type de service recherchez-vous ?")

    booking_keywords = ['réserver', 'reservation', 'réservation', 'comment', 'commander']
    if any(kw in message_lower for kw in booking_keywords):
        return ("Pour réserver un service :\n\n"
                "1. Recherchez le service souhaité\n"
                "2. Consultez le profil du prestataire\n"
                "3. Choisissez une date et un créneau horaire\n"
                "4. Confirmez votre réservation\n\n"
                "Le prestataire recevra votre demande et pourra l'accepter ou la refuser.")

    price_keywords = ['prix', 'tarif', 'coût', 'combien', 'cout']
    if any(kw in message_lower for kw in price_keywords):
        return ("Les tarifs varient selon le prestataire et le type de service. "
                "Chaque prestataire fixe ses propres prix. "
                "Vous pouvez comparer les tarifs en consultant la page des services "
                "et filtrer par prix.")

    account_keywords = ['compte', 'inscription', 'inscrire', 'profil', 'connecter']
    if any(kw in message_lower for kw in account_keywords):
        return ("Pour créer un compte :\n\n"
                "- Client : Inscrivez-vous en tant que client pour réserver des services\n"
                "- Prestataire : Inscrivez-vous en tant que prestataire pour proposer vos services\n\n"
                "Cliquez sur 'S'inscrire' en haut de la page pour commencer.")

    review_keywords = ['avis', 'note', 'notation', 'évaluer', 'evaluer', 'commentaire']
    if any(kw in message_lower for kw in review_keywords):
        return ("Après chaque service terminé, vous pouvez laisser un avis "
                "en notant le prestataire de 1 à 5 étoiles et en ajoutant un commentaire. "
                "Les avis aident les autres utilisateurs à choisir le bon prestataire.")

    help_keywords = ['aide', 'help', 'problème', 'probleme', 'question']
    if any(kw in message_lower for kw in help_keywords):
        return ("Je suis là pour vous aider ! Voici ce que je peux faire :\n\n"
                "- Vous aider à trouver un service\n"
                "- Expliquer comment réserver\n"
                "- Répondre aux questions sur les tarifs\n"
                "- Guider pour créer un compte\n"
                "- Informer sur les avis et notations\n\n"
                "Posez-moi votre question !")

    thanks_keywords = ['merci', 'remercie', 'thanks']
    if any(kw in message_lower for kw in thanks_keywords):
        return "De rien ! N'hésitez pas si vous avez d'autres questions. Bonne journée !"

    return ("Je n'ai pas bien compris votre demande. Voici ce que je peux faire :\n\n"
            "- Rechercher un service (tapez : 'je cherche un plombier')\n"
            "- Comment réserver (tapez : 'comment réserver')\n"
            "- Infos sur les prix (tapez : 'quels sont les tarifs')\n"
            "- Aide à l'inscription (tapez : 'comment créer un compte')\n\n"
            "N'hésitez pas à reformuler votre question !")


@csrf_exempt
@require_POST
def chat_api(request):
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '')

        if not user_message:
            return JsonResponse({'error': 'Message vide'}, status=400)

        response = get_chatbot_response(user_message)

        ChatMessage.objects.create(
            user=request.user if request.user.is_authenticated else None,
            session_key=request.session.session_key or '',
            message=user_message,
            response=response
        )

        return JsonResponse({'response': response})
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Format invalide'}, status=400)
