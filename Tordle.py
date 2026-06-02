import streamlit as st
from PIL import Image  # Import Image from Pillow
import streamlit.components.v1 as components
import random
from supabase import create_client

#Før første gang kjøring, husk :
#pip install streamlit
#pip install st-annotated-text
# pip install supabase

#Før hver kjøring husk
#cd Tordle
#tordle\scripts\activate 
#streamlit run tordle.py

#globale variabler
#gjett =[]
#liste = []
if "fors" not in st.session_state :
    st.session_state.fors = 1

if "gjett" not in st.session_state :
    st.session_state.gjett = ""
    
if "svarene" not in st.session_state :
    st.session_state.svarene = []

#if "rsnavn" not in st.session_state :
    st.session_state.rsnavn = "rsds"

if "resatt" not in st.session_state :
    st.session_state.resatt = False

if "dagensord" not in st.session_state :
    st.session_state.dagensord = ""

if "riktig" not in st.session_state :
    st.session_state.riktig = False
    
if "bokstavene" not in st.session_state :
    st.session_state.bokstavene = []

if "bokstat" not in st.session_state :
    st.session_state.bokstat = {}

dagensord = "TESTE"

ordlisten = []
brukteord = []
file_path = 'ordene.txt'
skrivefil_path = 'brukteord.txt'
bokstav_path = 'bokstavene.txt'


#Subrutiner ********************************

#Denne setter focus på input feltet. Kan gi problemer hvis det skal brukes på WEB o Streamlit Clouds

def focus_input(label_text):
    # Vi bruker querySelector som leter bredere og håndterer iframes bedre
    js_code = f"""
    <script>
        const focusScript = () => {{
            // Prøver både lokalt og via parent (for skyen)
            const doc = window.parent.document || document;
            const allInputs = doc.querySelectorAll('input');
            
            for (let input of allInputs) {{
                if (input.ariaLabel === "{label_text}" || input.placeholder === "{label_text}") {{
                    input.focus();
                    return;
                }}
            }}
        }};
        setTimeout(focusScript, 300); // Litt lenger delay for skyen
    </script>
    """
    components.html(js_code, height=0)

# Modul for å skrive ut listen over ordene som er lest
def lagre_fil(filsti,liste):
    with open(filsti, 'w',encoding='utf-8') as file:
        for item in liste:
        # Write each item followed by a newline character
           file.write(f"{item}\n")

#lese inn aktuelle ord i liste fra fil      
def les_inn_fil(filsti):
    with open(filsti, 'r', encoding='utf-8') as file:
        liste =[line.strip() for line in file]
    return(liste)

def vistastatur ():
    txt = "<h3>&nbsp &nbsp &nbsp"
    tell = 1
    for bokst in st.session_state.bokstavene:
        txt = txt + '<span style="background-color:'
        #<span style="background-color:yellow;">
        if st.session_state.bokstat[bokst] == 1:
            txt = txt + 'yellow;">'
        elif st.session_state.bokstat[bokst] == 2:
            txt = txt + 'green;">'
        elif st.session_state.bokstat[bokst] == 3:
            txt = txt + 'tomato;">'
        else:
            txt = txt + 'lightgrey;">'
        txt = txt + "&nbsp" + bokst + "&nbsp</span>&nbsp &nbsp"
        tell = tell + 1
        if tell > 11:
            txt=txt+"</h3>"
            under.write(txt,unsafe_allow_html=True )
            txt = "<h3>&nbsp&nbsp&nbsp  &nbsp &nbsp"
            if bokst == "Æ" :
                txt = txt + "&nbsp &nbsp"
            tell = 1
    txt = txt + "</h3>"
    
    under.write(txt,unsafe_allow_html=True )
     
 
    
def finnettord(dagensord):
    #Administrer dagens ord
    ordlisten = les_inn_fil(file_path)
    brukteord = les_inn_fil(skrivefil_path)
    st.session_state.bokstavene = les_inn_fil(bokstav_path)
    for tell in st.session_state.bokstavene:
      st.session_state.bokstat[tell] = 0

     
    # velg en tilfeldig fra Ordlisten, samt skriv den inn i brukte, samt skriv tilbake i ordlisten.
    dagensnummer = random.randint(0,len(ordlisten)-1 )
    dagensord = ordlisten.pop(dagensnummer)
    dagensord = dagensord.upper()
    brukteord.append(dagensord)
    # lagrer ikke for å slippe å gå tom, men disablet under test
    lagre_fil(file_path,ordlisten)
    lagre_fil(skrivefil_path,brukteord)
    st.session_state.dagensord = dagensord
    url = "https://sijvldeojhudmoxcnhnp.supabase.co"
    key = "sb_publishable_KqsH-SDei006sCtyLdkgCw_o8MAytNC"
    supabase = create_client(url, key)
    tekst = ' Oppprettet nytt ord : ' + dagensord
    result = supabase.table("app_log").insert({
        "source": "Tordle på internett",
        "user_name": "Torhild",
        "level": "Nytt ord generert",
        "message": tekst
    }).execute()
    

def restarte():
    st.session_state.riktig = False
    st.session_state.svarene = [] 
    st.session_state.dagensord = ""
    st.session_state.resatt = True
    focus_input("gjett")
    #st.session_state.fors = 1

def feire():
    with resultat.popover("RIKTIG !"):
        st.markdown("Trykk 'Restarte/Nytt ord' knappen for å starte på ny 👋")
        st.snow()
        st.balloons()
        #name = st.text_input("What's your name?")
        st.balloons()
        if st.session_state.riktig:
            st.session_state.rsdsknapp = sideunder.button("Restarte/Nytt ord",key="frdig",disabled=False,on_click=restarte)
            st.session_state.riktig = False
    st.balloons()
    st.snow()
    st.balloons()
    #over.success("Det var riktig ord !")
    

def retting ():
    teller = 0;
    ord = st.session_state.gjett.upper() 
    ledetekst = ""
    linje = "<h2>"  #stor bokstav
    try:
        for bokstav in ord :
            if st.session_state.dagensord[teller] == bokstav:
                linje = linje + '<span style="background-color:green;">' #Rett grønn
            else:
                if bokstav in st.session_state.dagensord :
                    linje =  linje + '<span style="background-color:yellow;">' #Litt rett, GUL
                else:
                    linje = linje + '<span style="background-color:tomato;">'    #Feil, RØD
        
            linje =  linje + "&nbsp" + bokstav + "&nbsp" + '</span>'
            teller = teller + 1
            
    except Exception:
        st.error("Ugyldig ord. Bruk bare bokstaver, 5 stk.")
    ledetekst = ledetekst + linje
    ledetekst = ledetekst + '</h2>'   
    st.session_state.svarene.append(ledetekst) 
    # resultat.write(st.session_state.svarene)               
    st.session_state.fors = st.session_state.fors +1
    
    #Brukte bokstaver
    teller= 0
    for bokst in st.session_state.gjett.upper() :
        if bokst in st.session_state.dagensord:
            if bokst == st.session_state.dagensord[teller] :
                st.session_state.bokstat[bokst] = 2
            else :
                if st.session_state.bokstat[bokst] == 0 :
                    st.session_state.bokstat[bokst] = 1
        else :
            st.session_state.bokstat[bokst] = 3
        teller = teller + 1
    
    
    #for tekst in st.session_state.svarene:
     #   resultat.write(tekst,unsafe_allow_html=True )
    if ord == st.session_state.dagensord :
        st.session_state.riktig = True
        st.session_state.gjett = ""
    else :    
        st.session_state.gjett = ""
    if st.session_state.riktig :
        feire()
    
    
#Hovedprogram *******************************************
#TEgne skjerm
img = Image.open("bognes.jpg") # Open the image file

#sidebar
st.sidebar.text("Ja, det gjeld altså ei henvendels.. ")
st.sidebar.image(img, width=200) # Display the image with a specified width
st.sidebar.text("Ja, men ka saa dæm ?")
st.sidebar.text("EDB utstyret dæms had gått soint, så dæm koin itj sei nå ...")
sideunder = st.sidebar.container(height=80,border=False)

# Hovedside oppsettet
over = st.container(height=50,border=False,gap="xxsmall")
st.title("TORDLE")
st.subheader("Torhilds egen Wordle/Ordle variant.")
nr = 0
resultat = st.container(height=600,gap="xxsmall")
for tekst in st.session_state.svarene:
    resultat.write(tekst,unsafe_allow_html=True )

innfelt = st.container(height=80,)

if  st.session_state.dagensord == "" :
    finnettord(st.session_state.dagensord)
#st.sidebar.text("Ordet er " + st.session_state.dagensord)

under = st.container(height=210)
vistastatur()

# Input med fokus
st.session_state.inn = innfelt.text_input("gjett",max_chars=5,key="gjett",on_change=retting,label_visibility="collapsed")
if not st.session_state.riktig :
   focus_input("gjett")
else :
   feire()
   st.session_state.riktig = False



