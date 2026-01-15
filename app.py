from altair import themes
import streamlit as st
import requests
import json
import openai
import time
import concurrent.futures
import threading

# Set your OpenAI API key here
openai.api_key = st.secrets["OPENAI_API_KEY"]

# Set page configuration to wide layout and remove top padding
st.set_page_config(layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    /* Reduce padding around dividers */
    .stMarkdown {
        padding-top: 0;
        padding-bottom: 0;
    }

    /* Change button color */
    .stButton>button {
        border: 2px solid #FF4B4B; /* Primary color for the button border */
        color: white;
        background-color: #FF4B4B; /* Primary color for the button */
    }

    /* Change button color on hover */
    .stButton>button:hover {
        border: 2px solid #000000; /* Primary color for the button border */
        color: white;
        background-color: #000000; /* Primary color for the button */
    }
    /* Remove top padding in the main search results window */
    .block-container {
        padding-top: 2rem;
        margin-top: 0rem;   
    }
    .st-emotion-cache-vk3wp9 {
      top: -50px;
    }
    .st-emotion-cache-12uahnh {
      top: -50px;
    }
    .logout-button {
        margin-top: 10rem;    
        padding-top: 20px;
    }
</style>
""", unsafe_allow_html=True)

def login():
    st.title("Login")
    # Display the image of the Swiss Alps
    #image_url = "https://www.example.com/swiss-alps.jpg"  # Replace with the actual URL of the image
    #st.image(image_url, use_column_width=True)
    
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        try:
            emailid = email.replace("@inrate.com","")
            if emailid in st.secrets:
                if password == st.secrets[emailid]:
                    st.session_state["authenticated"] = True
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid password!")
            else:
                st.error("Invalid email!")
        except Exception as e:
            st.error("Login failed!")

def main():
    # Add a logout button in the sidebar
    with st.sidebar:
        if st.button("Logout"):
            st.session_state["authenticated"] = False
            st.rerun()

    ps_category = {
        'Alcohol': '"beer" OR "liquor"  OR "vinyard" OR "licor" OR "bebidas éspirituosas" OR "bodega" OR "Spirituosen" OR "Bier" OR "Likör" OR "Wein" OR "alcohol" OR "spirits" OR "spirituous" OR "beer" OR "liqueur" OR "wine" OR "beverage" OR "spirit" OR "winery" OR "espíritus" OR "espirituoso" OR "cerveza" OR "lic" OR "vino" OR "bebida" OR "Getränk" OR "Alkohol" OR "醇" OR" 酒" OR "葡萄酒" OR " 威士忌酒" OR "啤酒" OR "朗姆酒" OR "饮料" OR "酿造" OR "精神"',
        'Tobacco': '"cigarette" OR "cigar" OR "tobacco" OR "filters" OR "cigarro" OR "tabaco" OR "cigarrillo" OR "filtros" OR "烟草" OR "雪茄" OR "香烟" OR "cigarettes" OR "cigars" OR "pipe" OR "tobacco" OR "cigarrillo" OR "cigarro" OR "pipa" OR "cachimba" OR "tabaco" OR "Zigarette" OR "Zigarre" OR "Tabak" or "Filter" OR "Pfeife"',
        'Gambling': '"gambling" OR "casino" OR "game of luck" OR "game of hazard" OR "game of chance" OR "lotteries" OR "juego de azar" OR "juego de la suerte" OR "loterías"  OR "赌场" OR "下注" OR "赌博" OR "betting" OR "blackjack" OR "gamble" OR "game" OR "sport ticket" OR "race track betting" OR "lottery"  OR "apuesta" OR "apostar" OR "juego" OR "loteria" OR "Glücksspiel" OR "Kasino" OR "Lotterien" OR "Wette OR "gaming" OR "pachinko" OR "sports book"',
        'Adult': '"pornography" OR "porn" OR "sexual abuse" OR "child abuse" OR "child trafficking" OR "women trafficking" OR "Pornografía" OR "porno" OR "Pornografía" OR "abuso infantil" OR "abuso sexual" OR "tráfico de niños"  OR "trata de mujeres" OR or "A 片" OR "成人" OR "adult"  OR "pornographic" OR "sex" OR "adulto" OR "sexo" OR "sexual" OR "Pornografie OR "Pornographie" OR "sexueller Missbrauch" OR "Kindesmissbrauch" OR "Kinderhandel" OR "Frauenhandel"',
        'Genetic': '"genetic" OR "GMO" OR "genetically modified" OR "gene technology" OR "biopiracy" OR "embryo" OR "stem cell" OR "biotech" OR "biotecnología" OR "clonación" OR "cloning" OR "transgen" OR "genetic engineering" OR "GM food"  OR "GVO" OR "genetically engineered" OR "therapeutic cloning" OR "gene farming" OR "gene therapy" OR "clone" OR "biotechnology" OR "Genética" OR "OMG OR "tecnología genética" OR "modificado genéticamente" OR "biopiratería" OR "embrión" OR "célula madre" OR "biotecnología" OR "ingeniería genética" OR "alimentos transgénicos" OR "xenotrasplantes" OR "clonación terapéutica" OR "agricultura gen" OR "terapia génica" OR "clon" OR "生物制品"  OR "genetically coded" OR "genetically reprogrammed" OR "recombinant proteins" OR "recombinant" OR "genético" OR "genéticamente modificado" OR "genetisch" OR "genetisch verändert" OR "Gentechnik" OR "Biopiraterie" OR "Stammzelle" OR "Biotechnologie" OR "Klonen" OR "genetically changed"',
        'Defence': '"agent orange"OR"aircraft carrier"OR"ammo"OR"ammunition"OR"ammunitions"OR"anti-personnel"OR"anti-personnel weapons"OR"anti-tank weapons"OR"APM"OR"arma"OR"armament"OR"armamento"OR"armas"OR"army"OR"autonomous weapons"OR"battle"OR"biological toxins"OR"biological weapons"OR"blinding laser weapons"OR"bombas de racimo"OR"bullet"OR"chemical incapacitants"OR"chemical weapons"OR"cluster bomb"OR"cluster bombs"OR"cluster munitions"OR"combat"OR"Convención de Ottawa"OR"convención sobre las armas"OR"CWC"OR"cyber weapons"OR"defence"OR"defensa"OR"defense"OR"depleted uranium"OR"dirty bombs"OR"disarmament"OR"drones"OR"ejército"OR"electromagnetic pulse weapons"OR"electromagnetic weapons"OR"energy weapons"OR"explosives"OR" flamethrowers"OR"fuel-air explosives"OR"grenade launchers"OR"guns"OR"incendiary weapons"OR"killer robots"OR"landmine"OR"landmines"OR"laser weapons"OR" marine"OR"militares"OR"military"OR"minas antipersonal"OR"minas terrestres"OR"mine"OR"missile"OR"nano weapons"OR"napalm"OR"non-lethal weapons"OR"nuclear weapons"OR"Ottawa convention"OR"particle beam weapons"OR"pistol"OR"pistola"OR"psychic weapons"OR"químicas"OR"radiological weapons"OR"rifle"OR"riot control agents"OR"small arms"OR"sonic weapons"OR"tasers"OR"tear gas"OR"thermobaric weapons"OR"weapon"OR"weapons"OR"weather modification weapons"OR"white phosphorus"OR"WMD"OR"军事"OR"军售"OR"战斗"OR"武器"OR"海军"OR"潜艇"OR"空军"OR"转基因"OR"防御"OR"集束弹药"',
        'Nuclear' : '"uranium" OR "nuclear" OR "atomic" OR "radioactive waste" OR "nuclear waste" OR "residuos nucleares" OR "residuos radiactivos" OR "uranio" OR "radioaktiv" OR "核融资" OR "Atom" OR "castor" OR "cooling" OR "dual use" OR "plutonium" OR "radioactive" OR "reactor" OR "uran" OR "atómico" OR "Nuklear" OR "atomar" OR "radioaktiver Abfall" OR "Atommüll" OR "Kerntechnik" OR "doppelte Verwendung" OR "radioaktiv" OR "Reaktor"',
        'Fossil Fuels': '"arctic" OR "arctic exploration" OR "arctic drilling" OR "deepwater drilling" OR "deepwater" OR "offshore" OR "deep-water" OR "arctic offshore" OR "oil sands" OR "tar sands" OR  "crude bitumen" OR "bituminous sands" OR "heavy oil upgrading" OR "heavy oil" OR "thermal coal" OR "energy coal" OR "steaming coal" OR "steam coal" OR "lignite" OR "brown coal"',
        'Palm Oil': '"Palm Oil" OR "Vegetable Oil" OR "Vegetable Fat" OR "Palm Kernel" OR "Palm Kernel Oil" OR "Palm Fruit Oil" OR "Palmate" OR "Palmitate" OR "Palmolein" OR "Glyceryl, Stearate" OR "Stearic Acid"  OR "Elaeis Guineensis" OR "Palmitic Acid" OR "Palm Stearine" OR "Palmitoyl Oxostearamide" OR "Palmitoyl Tetrapeptide-3" OR "Sodium Laureth Sulfate" OR "Sodium Lauryl Sulfate" OR "Sodium Kernelate" OR "Sodium Palm Kernelate"  OR  "Sodium Lauryl Lactylate/Sulphate" OR "Hyrated Palm Glycerides" OR "Etyl Palmitate" OR "Octyl Palmitate" OR "Palmityl Alcohol" OR "RSPO"',
        'Pesticides': '"pesticides" OR "herbicides" OR "fungicides" OR insecticides" OR "POPs" OR "pest control" OR "crop protection" OR "disease control" OR "rodenticides" OR "weedkillers" OR "algaecides" OR "miticides" OR "acaricides" OR "fumigants" OR "diethyltoluamide" OR "organochlorines" OR "organophosphates" OR "carbamates" OR "paraquat" OR "glyphosate" OR "propanil" OR "cyanide" OR "aluminium phosphate" OR "methyl bromide" OR "UV-328" OR "Polychlorinated biphenyls (PCB)" OR "Polychlorinated naphthalenes" OR "Perfluorooctanoic acid (PFOA)" OR "PFOA" OR "Perfluorohexane sulfonic acid (PFHxS)" OR "PFHxS" OR "Short-chain chlorinated paraffins (SCCPs)" OR "SCCPs" OR "endosulfan" OR "Tetrabromodiphenyl" OR "pentabromodiphenyl" OR "Toxaphene" OR "Aldrin" OR "Chlordane" OR "Chlordecone" OR "Decabromodiphenyl ether" OR "c-decaBDE" OR "Dechlorane Plus" OR "Dicofol" OR "Dieldrin" OR "Endrin" OR "Heptachlor" OR"Hexabromobiphenyl" OR "Hexabromocyclododecane (HBCDD)" OR "HBCDD" OR "Hexabromodiphenyl ether" and "heptabromodiphenyl ether" OR "Hexachlorobenzene (HCB)" OR "HCB" OR "Hexachlorobutadiene" OR "Alpha hexachlorocyclohexane" OR "Alpha-HCH" OR "Beta hexachlorocyclohexane" OR "Beta-HCH" OR "Lindane" OR "Methoxychlor" OR "Mirex" OR "Pentachlorobenzene" OR "Pentachlorophenol" OR "DDT" OR "Stockholm Convention" OR banned OR "POP" OR "Convention on Persistent Organic Pollutants"',
        'Abortion': '"abortion" OR "abortion pill" OR "miscarriage" OR "feticide" OR "abortifacients" OR "abortion drugs" OR "contraceptive surgical procedures" OR "methotrexate" OR "surgical abortion" OR "pregnancy termination facilities" OR "mifepristone" OR "misoprostol" OR "mifegyne" OR "cytotec" OR "carboprost" OR "sulprostone" OR gemeprost" OR&nbsp; "schwangerschaftsabbruch" OR "abtreibung" OR "abort"',
        'Animal Testing': '"Animal testing" OR "animal experimentation" OR " animal research" OR "in vivo testing" OR " laboratory animal" OR "laboratory rat" OR&nbsp; "experimental subject" OR "invertebrates" OR "vertebrates" OR "animal rights" OR "animal model" OR "animal welfare"',
        'Unconventional Drilling': '"arctic" OR  "arctic exploration" OR "arctic drilling" OR "deepwater drilling" OR "deepwater" OR "offshore" OR "deep-water" OR "arctic offshore" OR "oil sands" OR "tar sands" OR "crude bitumen" OR "bituminous sands" OR "heavy oil upgrading" OR "heavy oil"',
        'Contraception': '"condoms" OR "diaphragms" OR "intrauterine devices" OR "IUDs" OR "pill" OR "oral contraceptives" OR "spermicides" OR "cervical caps" OR "contraceptive implants" OR "contraceptive patches" OR "contraceptive vaccines" OR "birth control"',
        'Fur Speciality Leather' :'"fur" OR "leather" OR "specialty leather" OR "animal skin" OR "hides" OR "exotic hides" OR "safari hides" OR "animal" OR "fur farming" OR "breed" OR "tanning" OR "slink" OR "mink" OR "fox" OR "rabbit" OR "chinchillas" OR "lynxes" OR "hamster" OR "ostrich" OR "crocodile" OR "alligator" OR "buffalo hides" OR "snake" OR "python" OR "kangaroos" OR "exotic skins" OR "exotic leather" OR "lizard"',
        'Pork Products': '"pork" OR "pig" OR "hog" OR "animal husbandry" OR "meat"',
        'Predatory Lending': '"inappropriate lending practices" OR "unfair lending practices" OR "irresponsible lending practices" OR "inappropriate financing practices" OR "unfair financing practices" OR "irresponsible financing practices" OR "eligible" OR "consumer protection"',
        'Coal': '"thermal coal" OR "energy coal" OR "steaming coal" OR "steam coal"',
        'Cannabis': '"cannabis" OR "marijuana" OR "hemp" OR "CBD" OR "THC" OR "weed" OR "pot" OR "dispensary" OR "edibles" OR "tincture" OR "marihuana" OR "cáñamo" OR "mota" OR "hierba" OR "dispensario" OR "comestibles" OR "cultivo" OR "Cannabis" OR "Hanf" OR "Marihuana" OR "Gras" OR "Dispensarium" OR "大麻" OR "麻" OR "大麻制品" OR "提取物" OR "种植" OR "bud" OR "cannabis flower" OR "joint" OR "dab" OR "vape" OR "hash" OR "hashish" OR "indica" OR "sativa" OR "hybrid" OR "cannabinoid" OR "terpene" OR "resin" OR "shatter" OR "rosin" OR "油" OR "草药" OR "医用大麻" OR "medizinisches Cannabis"'
    }

    results_json = {}
    search_type = "Website + PDF Search"
    semaphore = threading.Semaphore(10)  # Limit to 3 concurrent threads
    lock = threading.Lock()

    def get_results(company, category, data):
        try:
            if data['search_information']:
                results_text = ". ".join([result['snippet'] for result in data['search_information'] if 'snippet' in result])
                summary = summarize_text(results_text)
                results_json[company][category] = {'summary_text': summary, 'summary': summary[:2]}
            else:
                retry_search(company, category)
        except Exception as e:
            # st.write(f"No search results found for {company} in {category}. Error: {str(e)}")
            retry_search(company, category)

    def retry_search(company, category):
        with semaphore:
            with lock:
                payload = {'api_key': st.secrets["SCRAPPER_KEY"], 'query': f'site:{company} {ps_category[category]}', 'num': '30'}
                results = requests.get('https://api.scraperapi.com/structured/google/search', params=payload)
                time.sleep(1)
            rjson = json.loads(results.text)
            temp_json = {'search_information': rjson.get('organic_results', [])}

            if temp_json['search_information']:
                results_text = ". ".join([result['snippet'] for result in temp_json['search_information'] if 'snippet' in result])
                summary = summarize_text(results_text)
                results_json[company][category] = {'summary_text': summary, 'summary': summary[:2]}
            else:
                results_json[company][category] = {'summary': "No"}
                # st.write(f"No search results found for {company} in {category}.")

    def get_saved_results(company, category, data):
        # print(data)
        gurl = f"https://www.google.com/search?q=site:{company} {ps_category[category]}"
        if data['search_information']:
            st.write("Summary:")
            st.info(results_json[company][category]['summary_text'])
            st.page_link(gurl, label="Check on Google", icon="🌎")
            st.write("Details:")
            for result in data['search_information']:
                st.markdown(f'[{result["title"]}]({result["link"]})')
                st.write(result.get('snippet', 'N/A'))
                st.divider()
        else:
            st.page_link(gurl, label="Check on Google", icon="🌎")
            st.write(f"No search results found for {company} in {category}.")

    def summarize_text(text):
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                temperature=0,
                messages=[
                    {"role": "system", 
                     "content": f"Based on the provided text, determine if the {company} or its subsidiaries are directly or indirectly involved in the {category} sector including (not limited to) in activities like manufacturing, producing, selling, or marketing {category}-related products or services. Respond with 'Yes' if there is a likelihood of {company}'s involvement based on evidence/ related keywords in the text. If the evidence is not conclusive, respond with 'No'. Please justify your answer by citing specific examples from the text. Do not make assumptions not supported by the text.",
                    },
                    {"role": "user", "content": text}
                    
                ]
            )
            return response.choices[0].message['content'].strip()
        except Exception as e:
            st.error(f"Error in summarization: {str(e)}")
            return "Summary unavailable."

    st.title('Inrate iScreen - Automated Product Screening')

    def run_request(company):
        start_time = time.time()
        results_json[company] = {}
        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = [executor.submit(run_request_cat, company, category, keywords) for category, keywords in ps_category.items() if category in selected_categories]
            concurrent.futures.wait(futures)
            end_time = time.time()  # Capture the end time
            elapsed_time = end_time - start_time
            formatted_time = time.strftime("%M:%S", time.gmtime(elapsed_time))  # Format the elapsed time as mm:ss
            results_json[company]['elapsed_time'] = formatted_time

    def run_request_cat(company, category, keywords):
        with semaphore:
            with lock:
                payload = {'api_key': st.secrets["SCRAPPER_KEY"], 'query': f'site:{company} {keywords}', 'num': '30'}
                results = requests.get('https://api.scraperapi.com/structured/google/search', params=payload)
                time.sleep(1)
            rjson = json.loads(results.text)
            temp_json = {'search_information': rjson.get('organic_results', [])}
            results_json[company][category] = temp_json

    with st.sidebar:
        st.title("Search configuration")
        st.write("**STEP 1: Search type**")
        search_type = st.radio("Select search type", ["Website + PDF Search (default)", "PDF only"])
        st.write("**STEP 2: Company website(s)**")
        company_list = st.text_area("Enter website(s) without 'www'", placeholder="Multiple website(s) on separate lines").split('\n')
        st.write("**STEP 3: Product screening categorie(s)**")
        all_inrate_options = st.checkbox("Inrate PS categories (default)", value=True)
        if all_inrate_options:
            selected_categories = [
                "Alcohol",
                "Tobacco",
                "Gambling",
                "Adult",
                "Genetic",
                "Defence",
                "Nuclear",
                "Fossil Fuels",
                "Palm Oil",
                "Pesticides"
                
            ]
            st.multiselect(
                "**Select categories**",
                list(ps_category.keys()),
                disabled=True,
                placeholder="All default PS categories selected",
            )
        else:
            selected_categories = st.multiselect(
                "**Select categories**", list(ps_category.keys())
            )
        st.divider()
        search_button = st.button('Start screening')

    if search_button:
        with st.spinner("Screening..."):
            for company in company_list:
                run_request(company)

        with st.spinner("Displaying results..."):
            for company, categories in results_json.items():
                elapsed_time = results_json[company].get('elapsed_time', '00:00')
                st.header(f"Results for {company} - Time taken: {elapsed_time}")
                for category in selected_categories:
                    data = categories.get(category, {'search_information': []})
                    get_results(company, category, data)
                    if results_json[company][category]['summary'] == "Ye":
                        with st.expander(f":red[{category}]"):
                            get_saved_results(company, category, data)
                    else:
                        with st.expander(f":blue[{category}]"):
                            get_saved_results(company, category, data)

if __name__ == '__main__':
    # Check if the user is authenticated
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if not st.session_state["authenticated"]:
        login()
    else:
        main()
