{#
Gabarit source lu par tools/genere_page_AC.py pour générer une fiche Twig par AC.
Le script remplace les marqueurs @@...@@ par les valeurs saisies ; les marqueurs
de blocs facultatifs sont remplacés par leur contenu ou par une chaîne vide.
Ne pas renommer ces marqueurs sans mettre à jour le script Python.
Les modifications de ce gabarit s'appliquent aux nouvelles fiches générées,
pas aux fichiers Twig déjà créés.
#}
{% extends 'base.html.twig' %}

{% block title %}@@AC_NUMBER@@ — Portfolio{% endblock %}

{% block body %}
    <nav aria-label="Fil d’Ariane" class="mb-4">
        <a href="/portfolio" class="link-info text-decoration-none">← Retour au portfolio</a>
    </nav>

    <header class="mb-5">
        <p class="text-uppercase text-info fw-bold mb-2">@@COMPETENCY@@</p>
        <h1 class="display-5 fw-bold mb-2">@@AC_NUMBER@@</h1>
        <p class="lead text-white-50 mb-3">@@AC_TITLE@@</p>
        <p class="text-white-50 mb-0"><strong>Niveau :</strong> @@COMPETENCY_LEVEL@@</p>
    </header>

    <section class="portfolio-panel portfolio-ac-panel mb-5" aria-labelledby="ac-preuve">
        <h2 class="h3 mb-2" id="ac-preuve">Preuve</h2>
        <div class="row g-3 mb-3">
            <div class="col-md-6">
                <div class="portfolio-field">
                    <h3 class="h6">Ressource / SAE associée</h3>
                    <div class="portfolio-fill-area">@@RESOURCE@@</div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="portfolio-field">
                    <h3 class="h6">Type de preuve</h3>
                    <div class="portfolio-fill-area">@@PROOF_TYPE@@</div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="portfolio-field">
                    <h3 class="h6">Titre / référence du document</h3>
                    <div class="portfolio-fill-area">@@DOCUMENT_REFERENCE@@</div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="portfolio-field">
                    <h3 class="h6">Date de réalisation</h3>
                    <div class="portfolio-fill-area">@@DATE@@</div>
                </div>
            </div>
        </div>

        <div class="portfolio-field mb-3">
            <h3 class="h6">Contexte de réalisation</h3>
            <div class="portfolio-fill-area">@@CONTEXT@@</div>
        </div>

        <div class="portfolio-field mb-3">
            <h3 class="h6">Description de la preuve</h3>
            <div class="portfolio-fill-area">@@PROOF_DESCRIPTION@@</div>
        </div>

        @@EVIDENCE_BLOCK@@

        <div class="row g-3">
            <div class="col-md-6">
                <div class="portfolio-field">
                    <h3 class="h6">Auto-évaluation (1 = débutant, 4 = autonome)</h3>
                    <div class="portfolio-fill-area">@@SELF_ASSESSMENT@@ / 4</div>
                </div>
            </div>
            @@EXTERNAL_LINK_BLOCK@@
        </div>

        @@TEACHER_APPRECIATION_BLOCK@@
    </section>

    <section aria-labelledby="ac-analyse">
        <h2 class="h3 mb-3" id="ac-analyse">Analyse réflexive</h2>
        <div class="portfolio-panel portfolio-ac-panel">
            <div class="portfolio-fill-area portfolio-analysis-area">
                @@REFLECTION_PARAGRAPHS@@
            </div>
        </div>
    </section>
{% endblock %}
