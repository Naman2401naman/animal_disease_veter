import streamlit as st
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.applications import ResNet50
from PIL import Image, ImageOps
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# --- Configuration ---
MODEL_PATH = "best.h5"
IMG_SIZE = 224

# Disease names (must match training order)
DISEASE_NAMES = [
    'Babesiosis',
    'Leishmaniasis',
    'Plasmodium_Malaria',
    'Toxoplasmosis_400X',
    'Toxoplasmosis_1000X',
    'Trypanosomiasis',
    'Trichomoniasis',
    'Healthy_RBC',
    'Healthy_WBC_400X',
    'Healthy_WBC_1000X'
]

# Disease categories for color coding
DISEASE_CATEGORIES = {
    'Babesiosis': 'critical',
    'Leishmaniasis': 'high',
    'Plasmodium_Malaria': 'urgent',
    'Toxoplasmosis_400X': 'moderate',
    'Toxoplasmosis_1000X': 'high',
    'Trypanosomiasis': 'critical',
    'Trichomoniasis': 'low',
    'Healthy_RBC': 'healthy',
    'Healthy_WBC_400X': 'healthy',
    'Healthy_WBC_1000X': 'healthy'
}

# Complete treatment database
TREATMENTS = {
    'Babesiosis': {
        'full_name': '🦠 Babesiosis (Babesia Parasite)',
        'severity': 'CRITICAL',
        'description': 'Blood parasite that destroys red blood cells',
        'symptoms': ['Severe anemia', 'Pale/yellow gums', 'Fever (103-105°F)', 'Weakness', 'Dark/red urine', 'Rapid breathing'],
        'immediate_action': [
            '🚨 CALL VET IMMEDIATELY - This is life-threatening',
            'Keep animal warm and quiet',
            'Do not give any food or water until vet says',
            'Note any ticks found on animal'
        ],
        'medication': 'Imidocarb dipropionate (Imizol) injection',
        'dosage': '3-5 mg/kg intramuscular, single dose',
        'duration': 'May repeat after 14 days',
        'side_effects': 'Temporary pain at injection site, salivation, vomiting',
        'monitoring': [
            'Blood test 2 days after treatment',
            'Repeat blood test at 2 weeks',
            'Monitor gum color daily',
            'Take temperature twice daily'
        ],
        'home_care': [
            'Complete rest for 2 weeks',
            'Iron-rich diet (liver, red meat)',
            'Fresh water always available',
            'Remove all ticks',
            'Use tick prevention medication'
        ],
        'when_to_call_vet': [
            'Gums turn white or yellow',
            'Collapse or extreme weakness',
            'Blood in urine',
            'High fever (>105°F)',
            'Difficulty breathing'
        ],
        'urgency': '🔴 EMERGENCY - See vet within 2-4 hours',
        'prognosis': 'Good if treated within 24-48 hours; 80-90% survival with prompt treatment',
        
        'prevention': 'Monthly tick prevention, check for ticks daily, avoid tick-infested areas'
    },
    
    'Leishmaniasis': {
        'full_name': '🦟 Leishmaniasis (Leishmania Parasite)',
        'severity': 'HIGH (Chronic)',
        'description': 'Parasitic disease spread by sandflies, affects skin and organs',
        'symptoms': ['Skin lesions/sores', 'Hair loss around eyes/nose', 'Weight loss', 'Long nails', 'Nosebleeds', 'Kidney problems'],
        'immediate_action': [
            '⚠️ This is ZOONOTIC (can spread to humans)',
            'Use gloves when handling affected areas',
            'Schedule vet appointment within 48 hours',
            'Isolate from other pets temporarily'
        ],
        'medication': 'Allopurinol (daily) + Miltefosine (monthly)',
        'dosage': 'Allopurinol: 10 mg/kg twice daily; Miltefosine: 2 mg/kg once daily',
        'duration': 'Lifelong treatment often required',
        'side_effects': 'Stomach upset, increased thirst, urinary stones',
        'monitoring': [
            'Blood test every 3 months',
            'Kidney function tests regularly',
            'Skin lesion checks weekly',
            'Weight monitoring monthly'
        ],
        'home_care': [
            'Apply prescribed topical ointments to lesions',
            'High-protein diet to support immune system',
            'Keep indoors during dawn/dusk',
            'Use sandfly-repellent collars',
            'Clean living area daily'
        ],
        'when_to_call_vet': [
            'New skin lesions appear',
            'Excessive nosebleeds',
            'Lethargy or loss of appetite',
            'Signs of kidney problems'
        ],
        'urgency': '🟡 HIGH - Schedule vet within 24-48 hours',
        'prognosis': 'Can be managed but rarely cured; requires lifelong monitoring',
        
        'prevention': 'Sandfly repellent products, keep indoors at night'
    },
    
    'Plasmodium_Malaria': {
        'full_name': '🦟 Plasmodium Infection (Malaria-type)',
        'severity': 'URGENT',
        'description': 'Blood parasite causing cyclical fever and anemia',
        'symptoms': ['Fever every 2-3 days', 'Anemia', 'Enlarged spleen', 'Weakness', 'Loss of appetite'],
        'immediate_action': [
            'Take temperature every 4 hours',
            'Schedule vet visit within 24 hours',
            'Keep mosquito-free environment',
            'Ensure good hydration'
        ],
        'medication': 'Chloroquine or Artemisinin-based drugs',
        'dosage': '10 mg/kg once, then 5 mg/kg at 6, 24, and 48 hours',
        'duration': '7-14 days',
        'side_effects': 'Nausea, vomiting, temporary blindness (rare)',
        'monitoring': [
            'Temperature every 4 hours during treatment',
            'Blood smear on days 3, 7, 14',
            'Check for anemia (gum color)',
            'Monitor appetite and energy'
        ],
        'home_care': [
            'Cooling measures during fever',
            'High-calorie, easily digestible food',
            'Multiple small meals daily',
            'Mosquito nets/screens',
            'Eliminate standing water'
        ],
        'when_to_call_vet': [
            'Fever above 105°F',
            'Seizures or disorientation',
            'Pale gums',
            'Difficulty breathing',
            'Not eating for 24+ hours'
        ],
        'urgency': '🟠 URGENT - Vet care within 12-24 hours',
        'prognosis': 'Good with treatment; 90%+ recovery rate',
        
        'prevention': 'Mosquito control, prophylactic drugs in endemic areas'
    },
    
    'Toxoplasmosis_400X': {
        'full_name': '🐱 Toxoplasmosis (Toxoplasma gondii)',
        'severity': 'MODERATE',
        'description': 'Protozoal infection, cats are primary carriers',
        'symptoms': ['Mild fever', 'Lethargy', 'Eye inflammation', 'Difficulty breathing', 'Neurological signs (rare)'],
        'immediate_action': [
            '⚠️ PREGNANT WOMEN: Avoid contact with litter/feces',
            'Wear gloves when cleaning litter',
            'Schedule vet visit within 2-3 days',
            'Isolate from pregnant people'
        ],
        'medication': 'Clindamycin or Trimethoprim-Sulfa',
        'dosage': 'Clindamycin: 10-20 mg/kg twice daily',
        'duration': '4-6 weeks',
        'side_effects': 'Diarrhea, vomiting, decreased appetite',
        'monitoring': [
            'Complete blood count at 2 and 4 weeks',
            'Monitor neurological function',
            'Check eye clarity weekly',
            'Observe behavior changes'
        ],
        'home_care': [
            'Complete FULL antibiotic course',
            'Scoop litter box daily',
            'Keep cat indoors only',
            'Feed only cooked or commercial food',
            'Prevent hunting of rodents/birds'
        ],
        'when_to_call_vet': [
            'Loss of coordination',
            'Seizures',
            'Blindness or eye cloudiness',
            'Severe lethargy',
            'Stops eating completely'
        ],
        'urgency': '🟡 MODERATE - Vet visit within 2-3 days',
        'prognosis': 'Excellent in healthy animals',
        
        'prevention': 'Keep cats indoors, feed commercial food only'
    },
    
    'Toxoplasmosis_1000X': {
        'full_name': '🐱 Toxoplasmosis - Severe (High parasite load)',
        'severity': 'HIGH',
        'description': 'Advanced Toxoplasma infection with high parasite burden',
        'symptoms': ['All Toxoplasmosis symptoms but more severe', 'Possible organ involvement', 'Neurological signs more likely'],
        'immediate_action': [
            '⚠️ More aggressive treatment needed',
            'Schedule vet visit within 24 hours',
            'All precautions for regular Toxoplasmosis',
            'May require hospitalization'
        ],
        'medication': 'Clindamycin + Pyrimethamine combination',
        'dosage': 'Higher doses, as prescribed by vet',
        'duration': '6-8 weeks or longer',
        'side_effects': 'Same as Toxoplasmosis_400X but monitor closely',
        'monitoring': [
            'More frequent blood tests',
            'Clinical exams every 2 weeks'
        ],
        'home_care': [
            'Same as Toxoplasmosis_400X with increased vigilance'
        ],
        'when_to_call_vet': [
            'Same as Toxoplasmosis_400X',
            'Lower threshold for concern'
        ],
        'urgency': '🟠 HIGH - Vet care within 24 hours',
        'prognosis': 'Fair to good with aggressive treatment',
        
        'prevention': 'Same as Toxoplasmosis_400X'
    },
    
    'Trypanosomiasis': {
        'full_name': '🪰 Trypanosomiasis (African Sleeping Sickness)',
        'severity': 'CRITICAL',
        'description': 'Serious blood parasite, often fatal if untreated',
        'symptoms': ['Extreme lethargy', 'Progressive weakness', 'Swollen lymph nodes', 'Weight loss', 'Anemia', 'Neurological decline'],
        'immediate_action': [
            '🚨 EMERGENCY - This is life-threatening',
            'Call vet immediately',
            'Do not attempt home treatment',
            'Keep animal warm and quiet',
            'Note any tsetse fly exposure'
        ],
        'medication': 'Diminazene aceturate or Isometamidium chloride',
        'dosage': '3.5-7 mg/kg intramuscular injection',
        'duration': 'Usually single dose, may repeat if severe',
        'side_effects': 'Pain at injection site, temporary paralysis, organ damage if overdosed',
        'monitoring': [
            'Blood test 3 days post-treatment',
            'Weekly checks for 4 weeks',
            'Neurological function assessment',
            'Complete blood count monthly for 3 months'
        ],
        'home_care': [
            'Complete bed rest for 2-4 weeks',
            'High-energy, easily digestible food',
            'Force feed if necessary (under vet guidance)',
            'Minimize all stress',
            'May need IV fluids'
        ],
        'when_to_call_vet': [
            'ANY worsening of symptoms',
            'Seizures or paralysis',
            'Complete loss of appetite',
            'Difficulty breathing',
            'Loss of consciousness'
        ],
        'urgency': '🔴 CRITICAL EMERGENCY - Immediate vet care',
        'prognosis': 'Fair if caught early; poor if neurological signs present',
       
        'prevention': 'Avoid tsetse fly habitats, use fly repellents'
    },
    
    'Trichomoniasis': {
        'full_name': '🦠 Trichomoniasis (Trichomonad Infection)',
        'severity': 'LOW-MODERATE',
        'description': 'Protozoal infection causing digestive or reproductive issues',
        'symptoms': ['Diarrhea (yellow-green)', 'Weight loss', 'Reproductive problems', 'Vaginal discharge', 'Infertility'],
        'immediate_action': [
            'Collect stool sample for vet',
            'Schedule appointment within 3-5 days',
            'Separate from other animals',
            'Maintain good hygiene'
        ],
        'medication': 'Metronidazole or Ronidazole',
        'dosage': 'Metronidazole: 25-50 mg/kg once or twice daily',
        'duration': '5-7 days',
        'side_effects': 'Nausea, neurological signs if overdosed, decreased appetite',
        'monitoring': [
            'Stool consistency daily',
            'Repeat fecal test 2 weeks post-treatment',
            'Monitor appetite',
            'Check for medication side effects'
        ],
        'home_care': [
            'Give medication with food',
            'Easily digestible diet',
            'Probiotics after treatment',
            'Clean water bowls twice daily',
            'Disinfect living area'
        ],
        'when_to_call_vet': [
            'Bloody diarrhea',
            'Complete loss of appetite',
            'Signs of dehydration',
            'Neurological signs',
            'No improvement after 3 days'
        ],
        'urgency': '🟢 MODERATE - Schedule vet within 3-5 days',
        'prognosis': 'Excellent - 95%+ cure rate',
        
        'prevention': 'Good hygiene, quarantine new animals'
    },
    
    'Healthy_RBC': {
        'full_name': '✅ Healthy Red Blood Cells',
        'severity': 'NONE - Healthy',
        'description': 'Normal red blood cells detected - No parasites present',
        'symptoms': ['None - Animal appears healthy'],
        'immediate_action': ['Continue routine care', 'Maintain preventive health measures'],
        'medication': 'No treatment needed',
        'dosage': 'N/A',
        'duration': 'N/A',
        'side_effects': 'N/A',
        'monitoring': ['Annual vet checkups', 'Regular blood work if senior animal'],
        'home_care': [
            'Continue balanced diet',
            'Regular exercise',
            'Fresh water daily',
            'Routine grooming',
            'Monitor for behavioral changes'
        ],
        'when_to_call_vet': [
            'Sudden changes in appetite',
            'Lethargy or weakness',
            'Pale gums',
            'Difficulty breathing'
        ],
        'urgency': '✅ NO URGENCY - Animal is healthy',
        'prognosis': 'Excellent - No disease detected',
        
        'prevention': 'Annual wellness exams, keep vaccinations current, monthly parasite prevention'
    },
    
    'Healthy_WBC_400X': {
        'full_name': '✅ Healthy White Blood Cells (400X)',
        'severity': 'NONE - Healthy',
        'description': 'Normal white blood cells - Healthy immune system',
        'symptoms': ['None - Normal immune function'],
        'immediate_action': ['Continue routine preventive care'],
        'medication': 'No treatment needed',
        'home_care': ['Maintain current care routine'],
        'urgency': '✅ NO URGENCY - Animal is healthy',
        'prognosis': 'Excellent - Healthy immune system',
        'prevention': 'Continue preventive healthcare'
    },
    
    'Healthy_WBC_1000X': {
        'full_name': '✅ Healthy White Blood Cells (1000X)',
        'severity': 'NONE - Healthy',
        'description': 'Normal white blood cells at high magnification',
        'symptoms': ['None - Normal immune cells'],
        'immediate_action': ['Continue routine care'],
        'medication': 'No treatment needed',
        'home_care': ['Maintain current care routine'],
        'urgency': '✅ NO URGENCY - Animal is healthy',
        'prognosis': 'Excellent - Healthy immune system',
        'prevention': 'Continue preventive healthcare'
    }
}

# --- Model Definition ---
def create_model(input_shape, num_classes):
    """Create ResNet50 model"""
    base = ResNet50(
        include_top=False,
        weights='imagenet',
        input_shape=input_shape,
        pooling='avg'
    )
    
    base.trainable = False
    
    inputs = keras.Input(shape=input_shape)
    x = keras.applications.resnet50.preprocess_input(inputs * 255.0)
    
    x = base(x, training=False)
    x = layers.Dropout(0.5)(x)
    x = layers.Dense(256, activation='relu')(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(num_classes, activation='softmax')(x)
    
    model = keras.Model(inputs, outputs)
    
    return model

# --- Model Loading ---
@st.cache_resource
def load_model_from_weights():
    """Builds the model architecture and loads weights."""
    try:
        model = create_model((IMG_SIZE, IMG_SIZE, 3), len(DISEASE_NAMES))
        model.load_weights(MODEL_PATH)
        return model
    except FileNotFoundError:
        st.error(f"❌ Model file not found at '{MODEL_PATH}'")
        return None
    except Exception as e:
        st.error(f"❌ Error loading model: {e}")
        return None

# --- Image Preprocessing ---
def preprocess_image(image_pil):
    """Prepares the uploaded image for the model."""
    img = ImageOps.fit(image_pil, (IMG_SIZE, IMG_SIZE), Image.Resampling.LANCZOS)
    img_rgb = img.convert('RGB')
    img_array = np.array(img_rgb, dtype=np.float32) / 255.0
    img_batch = np.expand_dims(img_array, axis=0)
    return img_batch

# --- Visualization Functions ---
def create_confidence_chart(probabilities, disease_names):
    """Create an interactive confidence bar chart"""
    # Sort by confidence
    sorted_indices = np.argsort(probabilities)[::-1][:5]  # Top 5
    sorted_probs = probabilities[sorted_indices] * 100
    sorted_names = [disease_names[i] for i in sorted_indices]
    
    # Color mapping
    colors = []
    for name in sorted_names:
        category = DISEASE_CATEGORIES.get(name, 'moderate')
        if category == 'critical':
            colors.append('#dc2626')  # red
        elif category == 'high' or category == 'urgent':
            colors.append('#ea580c')  # orange
        elif category == 'moderate':
            colors.append('#eab308')  # yellow
        elif category == 'healthy':
            colors.append('#16a34a')  # green
        else:
            colors.append('#3b82f6')  # blue
    
    fig = go.Figure(data=[
        go.Bar(
            y=sorted_names,
            x=sorted_probs,
            orientation='h',
            marker=dict(color=colors),
            text=[f'{p:.1f}%' for p in sorted_probs],
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title="Top 5 Predictions",
        xaxis_title="Confidence (%)",
        yaxis_title="",
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        showlegend=False
    )
    
    return fig

def get_severity_color(category):
    """Return color based on severity"""
    if category == 'critical':
        return '#dc2626', '🔴'
    elif category in ['high', 'urgent']:
        return '#ea580c', '🟠'
    elif category == 'moderate':
        return '#eab308', '🟡'
    elif category == 'healthy':
        return '#16a34a', '✅'
    else:
        return '#3b82f6', '🟢'

# --- Display Treatment Info ---
def display_treatment_info(disease_name, confidence):
    """Formats and displays the treatment info in Streamlit."""
    treatment = TREATMENTS.get(disease_name)
    
    if not treatment:
        st.error(f"❌ No treatment information found for {disease_name}")
        return

    # Header with colored background
    category = DISEASE_CATEGORIES.get(disease_name, 'moderate')
    color, emoji = get_severity_color(category)
    
    st.markdown(f"""
    <div style='padding: 20px; border-radius: 10px; background: linear-gradient(135deg, {color}22, {color}11); border-left: 5px solid {color}; margin-bottom: 20px;'>
        <h2 style='margin: 0; color: {color};'>{emoji} {treatment.get('full_name', disease_name)}</h2>
        <p style='margin: 10px 0 0 0; font-size: 1.1em;'>{treatment.get('description', 'N/A')}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Key Information Cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Severity", treatment.get('severity', 'N/A'))
    with col2:
        st.metric("Confidence", f"{confidence:.1f}%")
    
    
    # Urgency Alert
    urgency = treatment.get('urgency', 'N/A')
    if "EMERGENCY" in urgency or "CRITICAL" in urgency:
        st.error(f"### ⚠️ {urgency}")
    elif "HIGH" in urgency or "URGENT" in urgency:
        st.warning(f"### ⚠️ {urgency}")
    else:
        st.info(f"### ℹ️ {urgency}")
    
    # Main Information Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🩺 Symptoms & Action", "💊 Treatment", "🏠 Home Care", "📊 Monitoring"])
    
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### 🔍 Symptoms to Watch For")
            for item in treatment.get('symptoms', []):
                st.markdown(f"• {item}")
        with col2:
            st.markdown("#### ⚡ Immediate Actions")
            for item in treatment.get('immediate_action', []):
                st.markdown(f"• {item}")
    
    with tab2:
        st.markdown("#### 💊 Medication Details")
        info_col1, info_col2 = st.columns(2)
        with info_col1:
            st.markdown(f"**Drug:** {treatment.get('medication', 'N/A')}")
            st.markdown(f"**Dosage:** {treatment.get('dosage', 'N/A')}")
        with info_col2:
            st.markdown(f"**Duration:** {treatment.get('duration', 'N/A')}")
            st.markdown(f"**Side Effects:** {treatment.get('side_effects', 'N/A')}")
        
        st.markdown(f"**Prognosis:** {treatment.get('prognosis', 'N/A')}")
    
    with tab3:
        st.markdown("#### 🏠 Home Care Instructions")
        for item in treatment.get('home_care', []):
            st.markdown(f"• {item}")
        
        st.markdown("#### 🛡️ Prevention")
        prevention = treatment.get('prevention', 'N/A')
        if isinstance(prevention, list):
            for item in prevention:
                st.markdown(f"• {item}")
        else:
            st.markdown(f"• {prevention}")
    
    with tab4:
        st.markdown("#### 📊 Required Monitoring")
        for item in treatment.get('monitoring', []):
            st.markdown(f"• {item}")
        
        st.markdown("#### 📞 Call Vet Immediately If:")
        for item in treatment.get('when_to_call_vet', []):
            st.markdown(f"• **{item}**")

# --- Main Application ---
def main():
    # Page config
    st.set_page_config(
        page_title="Animal Disease Detection System",
        page_icon="🔬",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
        .main-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2rem;
            border-radius: 10px;
            color: white;
            text-align: center;
            margin-bottom: 2rem;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            padding: 0 24px;
            background-color: #f0f2f6;
            border-radius: 5px;
        }
        .stTabs [aria-selected="true"] {
            background-color: #667eea;
            color: white;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🔬 Animal Disease Detection & Care System</h1>
        <p>AI-Powered Microscopic Blood Analysis for Veterinary Parasitology</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/3209/3209283.png", width=100)
        st.title("About This System")
        st.info("""
        This AI system analyzes microscopic blood smear images to detect:
        
        **Parasitic Diseases:**
        • Babesiosis
        • Leishmaniasis
        • Malaria (Plasmodium)
        • Toxoplasmosis
        • Trypanosomiasis
        • Trichomoniasis
        
        **Healthy Cells:**
        • Normal RBCs
        • Normal WBCs
        """)
        
        st.warning("⚠️ **Important**: This is a screening tool only. Always consult a veterinarian for diagnosis and treatment.")
        
        st.markdown("---")
        st.markdown("### 📋 Quick Guide")
        st.markdown("""
        1. Upload a clear microscopic image
        2. Wait for AI analysis
        3. Review the diagnosis
        4. Follow treatment recommendations
        5. Consult your veterinarian
        """)
    
    # Load model
    model = load_model_from_weights()
    
    if model is None:
        return
    
    # File uploader
    st.markdown("### 📤 Upload Microscopic Image")
    uploaded_file = st.file_uploader(
        "Choose a microscopic blood smear image (JPG, PNG, TIFF)",
        type=["jpg", "jpeg", "png", "tiff"],
        help="Upload a clear, well-focused microscopic image of blood cells"
    )
    
    if uploaded_file is not None:
        image_pil = Image.open(uploaded_file)
        
        # Image display and analysis
        img_col, result_col = st.columns([1, 2])
        
        with img_col:
            st.markdown("#### 🖼️ Uploaded Image")
            st.image(image_pil, use_container_width=True)
            
            # Image info
            st.caption(f"Size: {image_pil.size[0]}x{image_pil.size[1]} pixels")
            st.caption(f"Format: {image_pil.format}")
        
        with result_col:
            with st.spinner("🔍 Analyzing image... Please wait..."):
                img_batch = preprocess_image(image_pil)
                prediction = model.predict(img_batch, verbose=0)
                
                probabilities = prediction[0]
                top_index = np.argmax(probabilities)
                predicted_disease = DISEASE_NAMES[top_index]
                confidence = probabilities[top_index] * 100
            
            # Display primary result
            st.markdown("#### 🎯 Primary Diagnosis")
            
            category = DISEASE_CATEGORIES.get(predicted_disease, 'moderate')
            color, emoji = get_severity_color(category)
            
            st.markdown(f"""
            <div style='padding: 20px; border-radius: 10px; background-color: {color}22; border: 2px solid {color};'>
                <h2 style='margin: 0; color: {color};'>{emoji} {predicted_disease}</h2>
                <h3 style='margin: 10px 0 0 0;'>Confidence: {confidence:.2f}%</h3>
            </div>
            """, unsafe_allow_html=True)
            
            # Confidence bar
            st.progress(int(confidence))
            
            # Show confidence chart
            st.markdown("#### 📊 All Predictions")
            fig = create_confidence_chart(probabilities, DISEASE_NAMES)
            st.plotly_chart(fig, use_container_width=True)
        
        # Detailed Information Section
        st.markdown("---")
        st.markdown("## 📋 Detailed Information & Treatment Guide")
        
        if confidence > 50:
            display_treatment_info(predicted_disease, confidence)
        else:
            st.warning("⚠️ **Low Confidence Detection**")
            st.markdown("""
            The AI model has low confidence in this diagnosis. This could mean:
            
            - The image quality is insufficient
            - The sample may not contain clear diagnostic features
            - Multiple conditions might be present
            - The sample may be outside the training data
            
            **Recommended Actions:**
            1. ✅ Try uploading a clearer, more focused image
            2. ✅ Ensure proper lighting and magnification
            3. ✅ Have a qualified microscopist examine the sample
            4. ✅ Consider additional laboratory tests
            5. ✅ Consult a veterinarian immediately if symptoms are present
            """)
            
            # Still show top predictions
            st.markdown("### Top Possible Diagnoses")
            sorted_indices = np.argsort(probabilities)[::-1][:3]
            
            for idx in sorted_indices:
                disease = DISEASE_NAMES[idx]
                prob = probabilities[idx] * 100
                with st.expander(f"{disease} ({prob:.1f}%)"):
                    display_treatment_info(disease, prob)
        
        # Additional Resources
        st.markdown("---")
        st.markdown("### 📚 Additional Resources")
        
        res_col1, res_col2, res_col3 = st.columns(3)
        
        with res_col1:
            st.info("""
            **🏥 Find a Vet**
            
            Use these resources to find qualified veterinarians:
            - AVMA Veterinary Finder
            - Local veterinary associations
            - Emergency animal hospitals
            """)
        
        with res_col2:
            st.info("""
            **📖 Learn More**
            
            Educational resources:
            - Merck Veterinary Manual
            - CDC Parasitic Diseases
            - WHO Vector Control
            """)
        
        with res_col3:
            st.info("""
            **🔬 Lab Testing**
            
            Additional diagnostics:
            - Complete Blood Count (CBC)
            - Blood smear examination
            - PCR testing
            - Serology tests
            """)
        
        # Final Disclaimer
        
    else:
        # Instructions when no file is uploaded
        st.info("""
        ### 👆 Get Started
        
        Please upload a microscopic blood smear image to begin analysis.
        
        **For best results:**
        - Use clear, well-focused images
        - Ensure proper lighting
        - Use appropriate magnification (400X or 1000X recommended)
        - Include multiple cells in the field of view
        - Avoid blurry or overexposed images
        """)
        
        # Sample images section
        st.markdown("### 📷 Sample Image Guidelines")
        
        sample_col1, sample_col2, sample_col3 = st.columns(3)
        
        with sample_col1:
            st.success("""
            **✅ Good Image Quality**
            - Clear focus
            - Proper lighting
            - Multiple cells visible
            - Appropriate magnification
            """)
        
        with sample_col2:
            st.warning("""
            **⚠️ Acceptable**
            - Slightly out of focus
            - Some lighting issues
            - Limited cell visibility
            """)
        
        with sample_col3:
            st.error("""
            **❌ Poor Quality**
            - Very blurry
            - Too dark/bright
            - No cells visible
            - Wrong magnification
            """)
        
        # Disease reference
        st.markdown("---")
        st.markdown("### 📖 Disease Reference Guide")
        
        disease_info_tab1, disease_info_tab2 = st.tabs(["🦠 Parasitic Diseases", "✅ Healthy Cells"])
        
        with disease_info_tab1:
            st.markdown("""
            #### Critical Diseases
            - **Babesiosis**: Tick-borne blood parasite, causes severe anemia
            - **Trypanosomiasis**: African sleeping sickness, often fatal
            
            #### High Priority Diseases
            - **Leishmaniasis**: Sandfly-borne, chronic condition
            - **Plasmodium (Malaria)**: Mosquito-borne, cyclical fever
            
            #### Moderate Priority Diseases
            - **Toxoplasmosis**: Common in cats, risk to pregnant women
            - **Trichomoniasis**: Digestive/reproductive issues, easily treated
            """)
        
        with disease_info_tab2:
            st.markdown("""
            #### Normal Blood Cells
            - **Healthy RBC**: Normal red blood cells, no parasites
            - **Healthy WBC 400X**: Normal white blood cells (lower magnification)
            - **Healthy WBC 1000X**: Normal white blood cells (higher magnification)
            
            If healthy cells are detected, continue routine preventive care!
            """)

if __name__ == "__main__":
    main()