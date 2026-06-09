import fitz
import os
import glob
import re

def clean_latex_for_pdf(text):
    if not text:
        return ""
    
    res = text
    
    # 1. Handle exponents with braces first
    res = re.sub(r'\^\{([^{}]+)\}', r'^(\1)', res)
    
    # 2. Remove LaTeX math mode delimiters
    res = res.replace("$$", "").replace("$", "")
    
    # 3. Translate simple LaTeX commands to safe PDF standard font representations
    replacements = [
        ("\\times", " × "),
        ("\\cdot", "·"),
        ("\\le", "<="),
        ("\\ge", ">="),
        ("\\approx", "≈"),
        ("\\ne", "!="),
        ("\\iff", "<=>"),
        ("\\implies", "=>"),
        ("\\parallel", "//"),
        ("\\alpha", "alpha"),
        ("\\theta", "theta"),
        ("\\circ", "°"),
        ("\\sum", "sum"),
        ("\\sin", "sin"),
        ("\\cos", "cos"),
        ("\\tan", "tan"),
        (" * ", " × "),
        ("*", " × "),
        ("^ème", "ème"),
        ("^°", "°"),
    ]
    for old, new in replacements:
        res = res.replace(old, new)
        
    # 4. Translate specific braced commands using regex
    # Vector: \vec{AB} -> vec(AB)
    res = re.sub(r'\\vec\{([^{}]+)\}', r'vec(\1)', res)
    # Angle: \widehat{BAC} -> angle(BAC)
    res = re.sub(r'\\widehat\{([^{}]+)\}', r'angle(\1)', res)
    # Square root: \sqrt{x} -> sqrt(x)
    res = re.sub(r'\\sqrt\{([^{}]+)\}', r'sqrt(\1)', res)
    # Text: \text{abc} -> abc
    res = re.sub(r'\\text\{([^{}]+)\}', r'\1', res)
    # Bar: \bar{1} -> 1..., \bar{x} -> bar(x)
    res = re.sub(r'\\bar\{1\}', '1...', res)
    res = re.sub(r'\\bar\{([^{}]+)\}', r'bar(\1)', res)
    
    # 5. Translate fractions: \frac{A}{B} -> A/B
    for _ in range(2):
        res = re.sub(r'\\frac\{([^{}]+)\}\{([^{}]+)\}', r'\1/\2', res)
    
    # 6. Clean up any remaining braces
    res = res.replace("{", "").replace("}", "")
    
    # 7. Clean up exponents
    res = re.sub(r'\^\(2\)', '²', res)
    res = re.sub(r'\^\(3\)', '³', res)
    res = re.sub(r'\^2', '²', res)
    res = re.sub(r'\^3', '³', res)
    
    # 8. Clean up extra spacing
    res = re.sub(r'\s*×\s*', ' × ', res)
    
    return res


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
    page.insert_textbox([50, 160, 545, 240], 
                         "CARMEL SAINT JOSEPH", 
                         fontsize=22, 
                         fontname="Helvetica-Bold", 
                         align=1, 
                         color=(0.14, 0.38, 0.92))
    
    page.insert_textbox([50, 260, 545, 440], 
                         "LIVRET D'AIDE\nET DE RAPPELS DE COURS", 
                         fontsize=26, 
                         fontname="Helvetica-Bold", 
                         align=1, 
                         color=(0.14, 0.38, 0.92))
    
    page.insert_textbox([50, 460, 545, 560], 
                         "Devoir de Vacances — Mathématiques\nClasse de Troisième (Entrée en Seconde)", 
                         fontsize=15, 
                         fontname="Helvetica", 
                         align=1, 
                         color=(0.28, 0.33, 0.41))
    
    page.insert_textbox([50, 700, 545, 750], 
                         "Ce livret d'accompagnement contient des indices et des rappels de cours pour chaque exercice afin de soutenir les élèves.", 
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
            hint_clean = clean_latex_for_pdf(data['hint'])
            reminder_clean = clean_latex_for_pdf(data['reminder'])
            hint_text = f"Indice: {hint_clean}"
            reminder_text = f"Rappel: {reminder_clean}"
            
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
    
    print(f"PDF combiné (Exercices + Aides) compilé à : {combined_pdf_path}")

def generate_html_booklet(output_path):
    # Generates a standalone beautiful HTML booklet that the user can print to PDF directly from the browser
    weeks_data = get_weeks_data()
    
    html = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Carmel Saint Joseph - Livret d'Aide 3ème</title>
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
    <h1 style="font-size: 20px; color: #7c3aed; margin-bottom: 5px; text-transform: uppercase; letter-spacing: 1px;">Carmel Saint Joseph</h1>
    <h1 style="margin-top: 0; font-size: 26px;">LIVRET D'AIDE ET DE RAPPELS DE COURS</h1>
    <h2>Devoir de Vacances de Mathématiques — Classe de Troisième</h2>
    <p style="text-align: center; font-style: italic; max-width: 600px; margin: 0 auto 40px auto; font-size: 14px;">
        Ce livret d'accompagnement est destiné aux élèves de 3ème pour travailler en autonomie avec des repères méthodologiques et des formules clés.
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
                "hint": "Pour le calcul $A$, réduis en produit de facteurs premiers ($25=5^2$, $49=7^2$, $18=2*3^2$). Pour $B$, développe $(\\sqrt{2}+\\sqrt{3})^2$. Pour le dénominateur, écris $\\sqrt{54} = 3\\sqrt{6}$ et $\\sqrt{24} = 2\\sqrt{6}$. Pour les inéquations, réduis au même dénominateur.",
                "reminder": "Propriétés : $a^n \\times a^m = a^{n+m}$. $(a^n)^m = a^{n \\times m}$. $a^{-n} = \\frac{1}{a^n}$. Pour les inéquations, si tu multiplies ou divises par un nombre négatif, inverse le sens de l'inégalité."
            },
            "Exercice 2 : Second degré & modélisation": {
                "hint": "1) $P(0)=c=4$ donne immédiatement $c=4$. Remplacer $x$ par $-1$ et $3$ pour obtenir un système de 2 équations à 2 inconnues ($a$ et $b$). 3) L'aire totale est de $24\\text{ m}^2$. La pelouse fait $8\\text{ m}^2$. Les carrés font $4x^2$. Équation : $24 - 4x^2 = 8$.",
                "reminder": "L'aire d'un carré est $x^2$. L'aire d'un rectangle est $L \\times l$. Résoudre $x^2 = k$ ($k > 0$) donne $x = \\sqrt{k}$ ou $x = -\\sqrt{k}$."
            },
            "Exercice 3, 4 & 5 ( Salah, Trigonométrie & Distances )": {
                "hint": "Ex 3: Soit $x$ le prix du livre et $y$ celui du stylo. Équation 1 : $5x + 2y = 35300$. Équation 2 (après hausse de $5\\%$ et baisse de $10\\%$) : $4(1.05x) + 3(0.90y) = 40515$. Ex 4: Remplace par les valeurs remarquables : $\\sin(45^\\circ)=\\frac{\\sqrt{2}}{2}$, $\\cos(30^\\circ)=\\frac{\\sqrt{3}}{2}$, $\\tan(60^\\circ)=\\sqrt{3}$. Notez que $\\cos(50^\\circ) = \\sin(40^\\circ)$. Ex 5: Dans le triangle $ABI$ rectangle en $I$ (ou $A$ selon l'angle droit), calcule $AI$ ou $BI$, puis dans $BIV$ rectangle en $I$, trouve $IV = BI \\times \\tan(7^\\circ)$.",
                "reminder": "Une hausse de $t\\%$ équivaut à multiplier par $(1 + t/100)$, une baisse par $(1 - t/100)$. Formules : $\\cos^2\\alpha + \\sin^2\\alpha = 1$, $\\cos = \\text{Adj}/\\text{Hyp}$, $\\sin = \\text{Opp}/\\text{Hyp}$, $\\tan = \\text{Opp}/\\text{Adj}$."
            },
            "Exercice 6 : Géométrie analytique (Repère)": {
                "hint": "2) Remplace $x_A$ et $y_A$ dans $y=5x+2$ pour vérifier l'appartenance. Pour $m$, remplace $x_C=-1$ et $y_C=m$. 3) Réciproque du théorème de Pythagore : $AB^2 + BC^2 = AC^2$ pour montrer que le triangle est rectangle.",
                "reminder": "Distance : $MN = \\sqrt{(x_N-x_M)^2 + (y_N-y_M)^2}$. Le milieu de l'hypoténuse est le centre du cercle circonscrit au triangle rectangle."
            },
            "Exercice 7 & 8 : Triangles semblables & Statistiques": {
                "hint": "Ex 7: Montre que $ABC$ et $APN$ ont deux angles égaux (l'angle droit et l'angle commun $\\widehat{BAC}$). Ex 8: Pour les effectifs cumulés croissants (ECC), additionne les effectifs successivement. Fréquence = $\\frac{\\text{Effectif}}{\\text{Effectif total}} \\times 100$.",
                "reminder": "Si deux triangles sont semblables, les rapports de leurs côtés homologues sont égaux : $\\frac{AP}{AB} = \\frac{AN}{AC} = \\frac{PN}{BC}$. Moyenne pondérée = $\\frac{\\sum (\\text{valeur} \\times \\text{effectif})}{\\text{effectif total}}$."
            },
            "Exercice 9 : Lecture graphique de fonction": {
                "hint": "a) Image : trouve $5$ sur l'axe des abscisses et lis son ordonnée sur la courbe. c) Antécédent de $2$ : trouve $2$ sur l'axe vertical et lis les abscisses des intersections.",
                "reminder": "Dans $k(x) = y$, $x$ est l'antécédent (axe horizontal) et $y$ est l'image (axe vertical)."
            }
        },
        2: {
            "Exercice 1 & 2 : Fractions & Puissances": {
                "hint": "Ex 1: $A$ et $B$ sont inverses si $A \\times B = 1$. Simplifie chaque fraction. Ex 2: Factorise le numérateur : $2^{2014} + 2^{2012} = 2^{2012}(2^2 + 1) = 2^{2012} \\times 5$.",
                "reminder": "Propriétés : $a^n / a^m = a^{n-m}$. $a^n \\times a^m = a^{n+m}$."
            },
            "Exercice 3 : Polynômes & Fractions rationnelles": {
                "hint": "2) Factorise $4-x^2 = (2-x)(2+x)$. Remarque que $3x-6 = 3(x-2) = -3(2-x)$ pour trouver le facteur commun. 3) Le dénominateur $Q(x)$ ne doit pas s'annuler.",
                "reminder": "Équation produit : $A \\times B = 0 \\iff A=0$ ou $B=0$. Les valeurs interdites sont les racines du dénominateur."
            },
            "Exercice 4 & 5 : Systèmes & Trigonométrie": {
                "hint": "Ex 4: Soit $x$ le nombre de pantalons et $y$ le nombre de chemises. Écris le prix total avec les réductions : $0.70 \\times 60000x + 0.80 \\times 40000 \\times 1 + 0.65 \\times 40000(y-1) = 262000$. Ex 5: Développe les carrés et regroupe les termes en utilisant $\\sin^2\\alpha + \\cos^2\\alpha = 1$.",
                "reminder": "Réduction de $t\\%$ = multiplier par $(1 - t/100)$. Formules : $\\cos^2\\alpha + \\sin^2\\alpha = 1$ et $\\tan\\alpha = \\sin\\alpha/\\cos\\alpha$."
            },
            "Exercice 6 : Vecteurs et Translations": {
                "hint": "Utilise les propriétés de la translation : $\\vec{IK} = \\vec{EF}$. $I$ est le milieu de $[EJ]$ car $J$ est le symétrique de $E$ par rapport à $I$.",
                "reminder": "Si $\\vec{IK} = \\vec{EF}$, alors $IFKE$ est un parallélogramme. Si $I$ est le milieu de $[EJ]$, alors $\\vec{EI} = \\vec{IJ}$."
            },
            "Exercice 7 : Droites & Cocyclicité": {
                "hint": "3) b) Montre que les triangles rectangles $OBC$ et $ODC$ partagent la même hypoténuse $[BC]$, donc ils ont le même cercle circonscrit de diamètre $[BC]$.",
                "reminder": "Des points sont cocycliques s'ils sont situés sur un même cercle."
            },
            "Exercice 8 : Diagonales & Centre de gravité": {
                "hint": "Le centre de gravité d'un triangle se trouve aux $\\frac{2}{3}$ de chaque médiane à partir du sommet. Vérifie cette proportion pour $K$ sur la diagonale.",
                "reminder": "Dans un rectangle, les diagonales se coupent en leur milieu. Propriété : $\\vec{AG} = \\frac{2}{3}\\vec{AA'}$."
            },
            "Exercice 9 : Étude de fonction": {
                "hint": "Pour $f(x) = (x-3)(x+1)$, calcule les images en remplaçant $x$ par la valeur. Pour les antécédents de $0$, résous $f(x) = 0$.",
                "reminder": "Une fonction peut avoir plusieurs antécédents mais une seule image. Équation produit : $A \\times B = 0 \\iff A=0$ ou $B=0$."
            },
            "Exercice 10 : Statistiques (Épaisseur des livres)": {
                "hint": "d) Épaisseur moyenne : somme des $(\\text{épaisseurs} \\times \\text{effectifs}) / 40$. e) Médiane : moyenne entre la $20^{\\text{ème}}$ et la $21^{\\text{ème}}$ valeur de la série ordonnée.",
                "reminder": "La médiane divise la population en deux parties d'effectifs égaux."
            }
        },
        3: {
            "Exercice 1 & 2 : Nombres décimaux & Systèmes": {
                "hint": "Ex 1: $3.1\\text{bar}$ s'écrit $\\frac{28}{9}$. Ex 2: $x$ boules rouges et $y$ blanches. $x+y+5=55$. Après don : $0.8x + 0.7y = 37$.",
                "reminder": "Pour résoudre un système, utilise la méthode de substitution ou de combinaison linéaire."
            },
            "Exercice 3 : Aire de surface composée": {
                "hint": "Aire hachurée = $\\text{Aire}(ABCD) - \\text{Aire}(GDEF) = (2x+1)(2x-1) - x^2 = 3x^2 - 1$. Résoudre $3x^2 - 1 = 26$.",
                "reminder": "Formule d'identité remarquable : $(a-b)(a+b) = a^2 - b^2$."
            },
            "Exercice 4 & 5 : Fonctions linéaires & Cercle": {
                "hint": "Ex 4: $f(x) = ax$. $f(2)=8 \\implies 2a=8 \\implies a=4$, donc $f(x)=4x$. Ex 5: Le triangle $EBF$ est inscrit dans un cercle ayant pour diamètre un de ses côtés $[BF]$, donc il est rectangle en $E$.",
                "reminder": "Un triangle inscrit dans un cercle de diamètre l'un de ses côtés est rectangle."
            },
            "Exercice 6 : Perpendiculaires et Carré": {
                "hint": "3) Le produit des coefficients directeurs de deux droites perpendiculaires est égal à $-1$ ($m \\times m' = -1$). 7) Un parallélogramme avec des diagonales perpendiculaires et de même longueur est un carré.",
                "reminder": "Coordonnées d'un vecteur : $\\vec{AB}(x_B-x_A; y_B-y_A)$."
            },
            "Exercice 7 & 8 : Bissectrice et Statistiques": {
                "hint": "Ex 7: La bissectrice coupe l'angle de $120^\\circ$ en deux angles de $60^\\circ$. Utilise le cosinus dans le triangle rectangle : $\\cos(60^\\circ) = \\frac{AM}{6} \\implies AM = 3\\text{ cm}$. Ex 8: Calcule l'âge moyen pondéré.",
                "reminder": "La tangente à un cercle est perpendiculaire au rayon passant par le point de tangence."
            },
            "Exercice 9 & 10 : Vitesse moyenne & Probabilités": {
                "hint": "Ex 9: Vitesse = Distance / Temps. Ex 10: $20$ boules au total. $P(\\text{rouge}) = \\frac{10}{20} = 0.5$. Si on ajoute $x$ boules bleues, la probabilité devient $\\frac{x}{20+x} = \\frac{1}{5}$.",
                "reminder": "Probabilité d'un événement = $\\frac{\\text{Nombre de cas favorables}}{\\text{Nombre de cas possibles}}$. Vitesse : $v = d/t$."
            }
        },
        4: {
            "Exercice 1 & 2 : Système d'équations & Factorisation": {
                "hint": "Ex 1: Soit $x$ le prix des pommes et $y$ celui des oranges. On a $x = 2y$ et $3x+5y=1375$. Remplace $x$ dans la deuxième équation. Ex 2: Remarque que $(2-x)^2 = (x-2)^2$ et $-8+2x^2 = 2(x-2)(x+2)$ pour factoriser par $(x-2)$.",
                "reminder": "Pour factoriser, cherche un facteur commun sous la forme d'un nombre ou d'une parenthèse."
            },
            "Exercice 3 : Trajet de billard (Trigonométrie)": {
                "hint": "Les angles au point $A$ sont de $40^\\circ$. Utilise la tangente dans les deux triangles rectangles de chaque côté de $A$ pour calculer les distances.",
                "reminder": "Dans un triangle rectangle, $\\tan(\\theta) = \\frac{\\text{Opposé}}{\\text{Adjacent}}$."
            },
            "Exercice 4 : Médiatrice en coordonnées": {
                "hint": "Montre que la droite $(d)$ passe par le milieu $M$ de $[BC]$ et que son coefficient directeur $m_d$ vérifie $m_d \\times m_{BC} = -1$.",
                "reminder": "La médiatrice est la droite perpendiculaire au segment en son milieu."
            },
            "Exercice 5 : QCM Interactif": {
                "hint": "Vérifie les propositions une par une. Pour la Q3, calcule la conso sans clim sur $40\\text{ km}$ ($3.6\\text{ L}$) et avec clim (+20%) sur $60\\text{ km}$ ($6.48\\text{ L}$). Q4: $m = \\frac{y_B-y_A}{x_B-x_A}$.",
                "reminder": "Le coefficient directeur de la droite $(AB)$ est $m = \\frac{y_B-y_A}{x_B-x_A}$."
            },
            "Exercice 6 & 7 : Statistiques & Vecteurs": {
                "hint": "Ex 6: Effectif total = $120$. Ex 7: Si $B$ est le symétrique de $A$ par rapport à $I$, alors $I$ est le milieu de $[AB]$.",
                "reminder": "Coordonnées du milieu : $x_I = \\frac{x_A+x_B}{2}$ et $y_I = \\frac{y_A+y_B}{2}$."
            },
            "Exercice 8 : Thalès & Tangente": {
                "hint": "Dans le triangle $AMO$, $(EN)$ est parallèle à $(AM)$. Applique le théorème de Thalès : $\\frac{OE}{OA} = \\frac{ON}{OM} = \\frac{EN}{AM}$.",
                "reminder": "Le théorème de Thalès s'applique dans un triangle avec deux droites parallèles."
            },
            "Exercice 9 : Probabilités (Plateau tournant)": {
                "hint": "Il y a $13$ cases (de $0$ à $12$). Les nombres premiers dans cette plage sont $2, 3, 5, 7, 11$ (soit $5$ nombres). 4) Chaque lancer est indépendant.",
                "reminder": "Un nombre premier n'est divisible que par $1$ et par lui-même ($0$ et $1$ ne sont pas premiers)."
            }
        }
    }

if __name__ == "__main__":
    compile_pdf()
