import fitz
import os
import glob

def compile_pdf():
    print("=== Démarrage de la compilation du Devoir de vacances ===")
    
    # 1. Search for original PDF
    pdf_files = glob.glob(r"c:\Users\user\Documents\2026\3eme\Devoir de vacances*.pdf")
    if not pdf_files:
        print("Erreur: PDF original non trouvé.")
        return
    
    original_pdf_path = pdf_files[0]
    print(f"PDF original trouvé: {os.path.basename(original_pdf_path)}")
    
    # We will output two PDF files:
    # A. The Livret d'aide (booklet of hints and reminders)
    # B. The Combined PDF (Original exercises + Booklet)
    
    # Let's write the HTML helper file first
    html_path = r"c:\Users\user\Documents\2026\3eme\livret_aides.html"
    generate_html_booklet(html_path)
    print(f"Livret d'aide HTML généré à: {html_path}")
    
    # Open the original PDF
    doc = fitz.open(original_pdf_path)
    
    # We will create a booklet of hints in PDF format using PyMuPDF textbox/drawing API
    booklet_doc = fitz.open()
    
    # Write the booklet cover page
    page = booklet_doc.new_page(width=595, height=842) # A4
    page.draw_rect([20, 20, 575, 822], color=(0.14, 0.38, 0.92), width=2)
    page.insert_textbox([50, 200, 545, 400], 
                         "LIVRET D'AIDE\nET DE RAPPELS DE COURS", 
                         fontsize=28, 
                         fontname="Helvetica-Bold", 
                         align=1, 
                         color=(0.14, 0.38, 0.92))
    
    page.insert_textbox([50, 410, 545, 500], 
                         "Devoir de Vacances — Mathématiques\nClasse de Troisième (Entrée en Seconde)", 
                         fontsize=16, 
                         fontname="Helvetica", 
                         align=1, 
                         color=(0.28, 0.33, 0.41))
    
    page.insert_textbox([50, 700, 545, 750], 
                         "Ce livret contient des indices et des rappels de cours pour chaque exercice afin d'accompagner les élèves en difficulté.", 
                         fontsize=10, 
                         fontname="Helvetica-Oblique", 
                         align=1, 
                         color=(0.58, 0.65, 0.65))

    # Add hints page-by-page
    weeks_data = get_weeks_data()
    
    for week_num, exercises in weeks_data.items():
        page = booklet_doc.new_page(width=595, height=842)
        # Week Header
        page.draw_rect([30, 30, 565, 60], color=(0.48, 0.22, 0.93), fill=(0.48, 0.22, 0.93))
        page.insert_text((40, 50), f"SEMAINE {week_num} — AIDES ET RAPPELS", fontsize=14, fontname="Helvetica-Bold", color=(1,1,1))
        
        y_cursor = 80
        for ex_name, data in exercises.items():
            # Estimate heights needed
            hint_text = f"Indice: {data['hint']}"
            reminder_text = f"Rappel: {data['reminder']}"
            
            ex_box_height = 140
            
            # Check page overflow
            if y_cursor + ex_box_height > 800:
                page = booklet_doc.new_page(width=595, height=842)
                # Week Header
                page.draw_rect([30, 30, 565, 60], color=(0.48, 0.22, 0.93), fill=(0.48, 0.22, 0.93))
                page.insert_text((40, 50), f"SEMAINE {week_num} — AIDES ET RAPPELS (Suite)", fontsize=14, fontname="Helvetica-Bold", color=(1,1,1))
                y_cursor = 80
            
            # Draw Exercise Title
            page.insert_text((35, y_cursor + 15), ex_name, fontsize=11, fontname="Helvetica-Bold", color=(0.48, 0.22, 0.93))
            
            # Draw Hint Box (light warning amber background)
            page.draw_rect([35, y_cursor + 25, 560, y_cursor + 75], color=(0.96, 0.62, 0.04), fill=(0.99, 0.98, 0.92), width=1)
            page.insert_textbox([40, y_cursor + 28, 555, y_cursor + 72], hint_text, fontsize=9, fontname="Helvetica")
            
            # Draw Reminder Box (light success green background)
            page.draw_rect([35, y_cursor + 80, 560, y_cursor + 130], color=(0.06, 0.72, 0.5), fill=(0.92, 0.99, 0.96), width=1)
            page.insert_textbox([40, y_cursor + 83, 555, y_cursor + 127], reminder_text, fontsize=9, fontname="Helvetica")
            
            y_cursor += 145

    # Save the Booklet
    booklet_pdf_path = r"c:\Users\user\Documents\2026\3eme\Livret_Aide_Devoir_Vacances.pdf"
    booklet_doc.save(booklet_pdf_path)
    booklet_doc.close()
    print(f"Livret d'aide PDF compilé à: {booklet_pdf_path}")
    
    # Merge Booklet with Original
    # Re-open original and booklet
    orig_doc = fitz.open(original_pdf_path)
    book_doc = fitz.open(booklet_pdf_path)
    
    combined_doc = fitz.open()
    combined_doc.insert_pdf(orig_doc)
    combined_doc.insert_pdf(book_doc)
    
    combined_pdf_path = r"c:\Users\user\Documents\2026\3eme\Devoir_de_vacances_avec_aides.pdf"
    combined_doc.save(combined_pdf_path)
    
    orig_doc.close()
    book_doc.close()
    combined_doc.close()
    
    print(f"PDF combiné (Exercices + Aides) compilé à: {combined_pdf_path}")
    print("=== Compilation terminée avec succès ! ===")

def generate_html_booklet(output_path):
    # Generates a standalone beautiful HTML booklet that the user can print to PDF directly from the browser
    weeks_data = get_weeks_data()
    
    html = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Livret d'Aide - Devoir de Vacances 3ème</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css">
    <script src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/contrib/auto-render.min.js"></script>
    <script>
        document.addEventListener("DOMContentLoaded", function() {
            renderMathInElement(document.body, {
                delimiters: [
                    {left: "$$", right: "$$", display: true},
                    {left: "$", right: "$", display: false},
                    {left: "\\(", right: "\\)", display: false},
                    {left: "\\[", right: "\\]", display: true}
                ],
                throwOnError: false
            });
        });
    </script>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; margin: 40px; }
        h1 { text-align: center; color: #2563eb; font-size: 28px; margin-bottom: 5px; }
        h2 { text-align: center; color: #475569; font-size: 18px; margin-bottom: 40px; }
        .week-sec { margin-top: 40px; page-break-before: always; }
        .week-title { color: #7c3aed; font-size: 20px; border-bottom: 2px solid #7c3aed; padding-bottom: 5px; margin-bottom: 20px; }
        .ex-card { margin-bottom: 30px; page-break-inside: avoid; }
        .ex-title { font-weight: bold; color: #1e293b; font-size: 16px; margin-bottom: 10px; }
        .box { padding: 15px; border-radius: 8px; margin-bottom: 10px; font-size: 14px; }
        .hint-box { background-color: #fffbeb; border-left: 5px solid #d97706; }
        .reminder-box { background-color: #f0fdf4; border-left: 5px solid #16a34a; }
        .box-title { font-weight: bold; margin-bottom: 5px; }
        .hint-box .box-title { color: #b45309; }
        .reminder-box .box-title { color: #15803d; }
        @media print {
            body { margin: 20px; }
            .week-sec { page-break-before: always; }
        }
    </style>
</head>
<body>
    <h1>LIVRET D'AIDE ET DE RAPPELS DE COURS</h1>
    <h2>Devoir de Vacances de Mathématiques — Classe de Troisième</h2>
    <p style="text-align: center; font-style: italic; max-width: 600px; margin: 0 auto 40px auto; font-size: 14px;">
        Ce livret est destiné aux élèves ayant besoin de repères méthodologiques et de formules clés pour travailler en autonomie sur leur devoir de vacances de 3ème.
    </p>
"""
    
    for week_num, exercises in weeks_data.items():
        html += f'<div class="week-sec">\n<h3 class="week-title">Semaine {week_num}</h3>\n'
        for ex_name, data in exercises.items():
            html += f'  <div class="ex-card">\n    <div class="ex-title">{ex_name}</div>\n'
            html += f'    <div class="box hint-box"><div class="box-title">💡 Indice</div>{data["hint"]}</div>\n'
            html += f'    <div class="box reminder-box"><div class="box-title">📚 Rappel de cours</div>{data["reminder"]}</div>\n'
            html += '  </div>\n'
        html += '</div>\n'
        
    html += "</body>\n</html>"
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

def get_weeks_data():
    return {
        1: {
            "Exercice 1 : Calculs & Inéquations": {
                "hint": "Pour le calcul A, réduis en produit de facteurs premiers (25=5^2, 49=7^2, 18=2*3^2). Pour B, développe (\\sqrt{2}+\\sqrt{3})^2. Pour le dénominateur, écris \\sqrt{54} = 3\\sqrt{6} et \\sqrt{24} = 2\\sqrt{6}.",
                "reminder": "Propriétés : a^n * a^m = a^{n+m}. (a^n)^m = a^{nm}. a^{-n} = 1/a^n. Pour les inéquations, si tu multiplies ou divises par un nombre négatif, inverse le sens de l'inégalité."
            },
            "Exercice 2 : Second degré & modélisation": {
                "hint": "1) P(0)=4 donne immédiatement c=4. Remplacer x par -1 et 3 pour obtenir un système de 2 équations à 2 inconnues (a et b). 3) L'aire totale est de 24 m^2. La pelouse fait 8 m^2. Les carrés font 4x^2. Équation : 24 - 4x^2 = 8.",
                "reminder": "L'aire d'un carré est x^2. L'aire d'un rectangle est L * l. Résoudre x^2 = k donne x = \\sqrt{k} ou x = -\\sqrt{k}."
            },
            "Exercice 3 : Système d'équations (Salah)": {
                "hint": "Soit x le prix du livre et y celui du stylo. Équation 1 : 5x + 2y = 35300. Équation 2 : après hausse de 5% (1,05x) et baisse de 10% (0,90y) : 4(1,05x) + 3(0,90y) = 40515.",
                "reminder": "Une augmentation de t% équivaut à multiplier par (1 + t/100). Une diminution de t% équivaut à multiplier par (1 - t/100)."
            },
            "Exercice 4 : Valeurs trigonométriques exactes": {
                "hint": "Remplacer par les valeurs remarquables : \\sin(45^\\circ)=\\frac{\\sqrt{2}}{2}, \\cos(30^\\circ)=\\frac{\\sqrt{3}}{2}, \\tan(60^\\circ)=\\sqrt{3}. Notez que \\cos(50^\\circ) = \\sin(40^\\circ).",
                "reminder": "Propriété : \\cos^2(x) + \\sin^2(x) = 1. Si deux angles sont complémentaires (a+b=90^\\circ), alors \\cos(a) = \\sin(b)."
            },
            "Exercice 5 : Distance île-voilier": {
                "hint": "Dans le triangle ABI rectangle en I, \\cos(75^\\circ) = AI/AB donc AI = 200 * \\cos(75^\\circ). Dans le triangle BIV rectangle en I, utilise l'angle de 7^\\circ et la longueur BI pour trouver IV.",
                "reminder": "Rapports : \\cos = Adj/Hyp, \\sin = Opp/Hyp, \\tan = Opp/Adj."
            },
            "Exercice 6 : Géométrie analytique (Repère)": {
                "hint": "2) Remplace x_A et y_A dans y=5x+2 pour vérifier l'appartenance. Pour m, remplace x_C=-1 et y_C=m. 3) Pythagore : AB^2 + BC^2 = AC^2 pour le triangle rectangle.",
                "reminder": "Distance : MN = \\sqrt{(x_N-x_M)^2 + (y_N-y_M)^2}. Le milieu de l'hypoténuse est le centre du cercle circonscrit."
            },
            "Exercice 7 : Triangles semblables": {
                "hint": "2) Montre que les triangles ABC et APN ont deux angles égaux (l'angle droit et l'angle commun BAC). Leurs côtés sont proportionnels.",
                "reminder": "Théorème : si deux triangles sont semblables, les rapports de leurs côtés homologues sont égaux : AP/AB = AN/AC = PN/BC."
            },
            "Exercice 8 : Statistiques (livres)": {
                "hint": "Pour les effectifs cumulés croissants, additionne les effectifs successivement. Fréquence = Effectif / Effectif total * 100.",
                "reminder": "Moyenne pondérée = (somme des valeurs * effectifs) / effectif total."
            },
            "Exercice 9 : Lecture graphique de fonction": {
                "hint": "a) Image : trouve 5 sur l'axe des abscisses et lis son ordonnée sur la courbe. c) Antécédent de 2 : trouve 2 sur l'axe vertical et lis les abscisses des intersections.",
                "reminder": "k(x) = y. x est l'antécédent (axe horizontal) et y est l'image (axe vertical)."
            }
        },
        2: {
            "Exercice 1 & 2 : Fractions & Puissances": {
                "hint": "Ex 1: A et B sont inverses si A * B = 1. Simplifie chaque fraction. Ex 2: Factorise le numérateur : 2^{2014} + 2^{2012} = 2^{2012}(2^2 + 1) = 2^{2012} * 5.",
                "reminder": "Propriétés : a^n / a^m = a^{n-m}."
            },
            "Exercice 3 : Polynômes & Fractions rationnelles": {
                "hint": "2) Factorise 4-x^2 = (2-x)(2+x). Remarque que 3x-6 = 3(x-2) = -3(2-x) pour trouver le facteur commun. 3) Le dénominateur Q(x) ne doit pas s'annuler.",
                "reminder": "Équation produit : A * B = 0 ssi A=0 ou B=0. Les valeurs interdites sont les racines du dénominateur."
            },
            "Exercice 4 : Systèmes & Réductions": {
                "hint": "Soit x le nombre de pantalons et y le nombre de chemises. Écris le prix total payé avec les réductions appliquées (0,70 pour les pantalons, etc.).",
                "reminder": "Réduction de 20% = multiplier par 0,80. Réduction de 30% = multiplier par 0,70."
            },
            "Exercice 5 : Trigonométrie": {
                "hint": "1) Développe les carrés et regroupe les termes en utilisant \\sin^2\\alpha + \\cos^2\\alpha = 1. 2) Réduis au même dénominateur.",
                "reminder": "Formule : \\cos^2\\alpha + \\sin^2\\alpha = 1 et \\tan\\alpha = \\sin\\alpha/\\cos\\alpha."
            },
            "Exercice 6 : Vecteurs et Translations": {
                "hint": "Utilise les propriétés de la translation : \\vec{IK} = \\vec{EF}. I est le milieu de [EJ] car J est le symétrique de E par rapport à I.",
                "reminder": "Si \\vec{IK} = \\vec{EF}, alors IFKE est un parallélogramme."
            },
            "Exercice 7 : Droites & Cocyclicité": {
                "hint": "3) b) Montre que les triangles rectangles OBC et ODC partagent la même hypoténuse, donc le même cercle circonscrit.",
                "reminder": "Des points sont cocycliques s'ils sont situés sur un même cercle."
            },
            "Exercice 8 : Diagonales & Centre de gravité": {
                "hint": "Le centre de gravité d'un triangle se trouve aux 2/3 de chaque médiane à partir du sommet. Vérifie cette proportion pour K sur la diagonale.",
                "reminder": "Dans un rectangle, les diagonales se coupent en leur milieu."
            },
            "Exercice 9 : Étude de fonction": {
                "hint": "f(x) = (x-3)(x+1). Pour les images, remplace x par la valeur. Pour les antécédents de 0, résous f(x) = 0.",
                "reminder": "Une fonction peut avoir plusieurs antécédents mais une seule image."
            },
            "Exercice 10 : Statistiques (livres)": {
                "hint": "d) Épaisseur moyenne : somme des (épaisseurs * effectifs) / 40. e) Médiane : moyenne entre la 20ème et la 21ème valeur.",
                "reminder": "La médiane coupe l'effectif en deux parties égales."
            }
        },
        3: {
            "Exercice 1 & 2 : Nombres décimaux & Systèmes": {
                "hint": "Ex 1: 3,1bar s'écrit 28/9. Ex 2: x rouges et y blanches. x+y+5=55. Après don : 0,8x + 0,7y = 37.",
                "reminder": "Pour résoudre un système, utilise la substitution ou l'élimination."
            },
            "Exercice 3 : Aire de surface composée": {
                "hint": "Aire hachurée = Aire(ABCD) - Aire(GDEF) = (2x+1)(2x-1) - x^2 = 3x^2 - 1. Résoudre 3x^2 - 1 = 26.",
                "reminder": "Formule : (a-b)(a+b) = a^2 - b^2."
            },
            "Exercice 4 & 5 : Fonctions linéaires & Cercle": {
                "hint": "Ex 4: f(x) = ax. f(2)=8 donc a=4. f(x)=4x. Ex 5: Le triangle EBF est inscrit dans un cercle ayant pour diamètre un de ses côtés, donc il est rectangle.",
                "reminder": "Un triangle inscrit dans un cercle de diamètre [AB] est rectangle."
            },
            "Exercice 6 : Perpendiculaires et Carré": {
                "hint": "3) Le produit des coefficients directeurs de deux droites perpendiculaires est égal à -1. 7) Un parallélogramme avec diagonales perpendiculaires et égales est un carré.",
                "reminder": "Vecteurs : \\vec{AB}(x_B-x_A; y_B-y_A)."
            },
            "Exercice 7 & 8 : Bissectrice et Statistiques": {
                "hint": "Ex 7: La bissectrice coupe l'angle de 120 en deux de 60. Utilise le cosinus dans le triangle rectangle. Ex 8: Calcule l'âge moyen pondéré.",
                "reminder": "La tangente à un cercle est perpendiculaire au rayon passant par ce point."
            },
            "Exercice 9 & 10 : Vitesse moyenne & Probabilités": {
                "hint": "Ex 9: Vitesse = Distance / Temps. Ex 10: 20 boules en tout. P(rouge) = 10/20 = 1/2. Si on ajoute x boules bleues, la probabilité est x/(20+x) = 1/5.",
                "reminder": "La probabilité d'un événement est le nombre de cas favorables divisé par le nombre de cas possibles."
            }
        },
        4: {
            "Exercice 1 & 2 : Système d'équations & Factorisation": {
                "hint": "Ex 1: x = 2y. Remplace x dans les autres équations. Ex 2: Note que (2-x)^2 = (x-2)^2 et -8+2x^2 = 2(x-2)(x+2) pour trouver le facteur commun.",
                "reminder": "Pour factoriser, cherche un facteur commun sous la forme d'un nombre ou d'une parenthèse."
            },
            "Exercice 3 : Trajet de billard (Trigonométrie)": {
                "hint": "Les angles au point A sont de 40. Utilise la tangente dans les deux triangles rectangles pour calculer les distances.",
                "reminder": "tangente = opposé / adjacent."
            },
            "Exercice 4 : Médiatrice en coordonnées": {
                "hint": "Montre que la droite (d) passe par le milieu M de [BC] et que son coefficient directeur m_d vérifie m_d * m_{BC} = -1.",
                "reminder": "La médiatrice est perpendiculaire au segment en son milieu."
            },
            "Exercice 5 : QCM Interactif": {
                "hint": "Vérifie les propositions une par une. Pour la Q3, calcule la conso sans clim sur 40km et avec clim (+20%) sur 60km.",
                "reminder": "Le coefficient directeur de la droite (AB) est m = (y_B-y_A)/(x_B-x_A)."
            },
            "Exercice 6 & 7 : Statistiques & Vecteurs": {
                "hint": "Ex 6: Effectif total = 120. Ex 7: Si B est le symétrique de A par rapport à I, alors I est le milieu de [AB].",
                "reminder": "Coordonnées du milieu : x_I = (x_A+x_B)/2."
            },
            "Exercice 8 : Thalès & Tangente": {
                "hint": "Dans le triangle AMO, (EN) est parallèle à (AM). Applique le théorème de Thalès : OE/OA = ON/OM = EN/AM.",
                "reminder": "Le théorème de Thalès nécessite deux droites parallèles coupant deux droites sécantes."
            },
            "Exercice 9 : Probabilités (Plateau tournant)": {
                "hint": "Il y a 13 cases (de 0 à 12). Les nombres premiers sont 2, 3, 5, 7, 11 (5 nombres). 4) Chaque lancer est indépendant.",
                "reminder": "Un nombre premier n'est divisible que par 1 et par lui-même (1 n'est pas premier)."
            }
        }
    }

if __name__ == "__main__":
    compile_pdf()
