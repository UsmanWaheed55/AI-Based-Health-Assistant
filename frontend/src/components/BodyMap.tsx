'use client';

import { useState } from 'react';

interface BodyRegion {
  id: string;
  name: string;
  nameUrdu: string;
  symptoms: string[];
  symptomsUrdu: string[];
  path: string; // SVG path data
}

interface BodyMapProps {
  onSymptomSelect: (symptom: string) => void;
  language: 'en' | 'ur';
}

const BODY_REGIONS: BodyRegion[] = [
  {
    id: 'head',
    name: 'Head',
    nameUrdu: 'سر',
    symptoms: ['Headache', 'Dizziness', 'Head injury'],
    symptomsUrdu: ['سر درد', 'چکر', 'سر کی چوٹ'],
    path: 'M200 60 Q180 40, 200 30 Q220 40, 200 60 Z',
  },
  {
    id: 'face',
    name: 'Eyes/Face',
    nameUrdu: 'آنکھیں/چہرہ',
    symptoms: ['Eye pain', 'Vision problems', 'Facial swelling', 'Jaw pain'],
    symptomsUrdu: ['آنکھ میں درد', 'بینائی کی پریشانی', 'چہرے کی سوجن', 'جبڑے میں درد'],
    path: 'M180 70 L220 70 L220 90 L180 90 Z',
  },
  {
    id: 'throat',
    name: 'Neck/Throat',
    nameUrdu: 'گردن/گلا',
    symptoms: ['Sore throat', 'Neck pain', 'Difficulty swallowing', 'Swollen glands'],
    symptomsUrdu: ['گلے میں خراش', 'گردن میں درد', 'نگلنے میں دشواری', 'سوجن غدود'],
    path: 'M190 95 L210 95 L210 110 L190 110 Z',
  },
  {
    id: 'chest',
    name: 'Chest/Heart',
    nameUrdu: 'سینہ/دل',
    symptoms: ['Chest pain', 'Shortness of breath', 'Palpitations', 'Cough'],
    symptomsUrdu: ['سینے میں درد', 'سانس کی تکلیف', 'دھڑکن تیز', 'کھانسی'],
    path: 'M170 115 L230 115 L230 180 L170 180 Z',
  },
  {
    id: 'abdomen',
    name: 'Stomach/Abdomen',
    nameUrdu: 'پیٹ',
    symptoms: ['Abdominal pain', 'Nausea', 'Vomiting', 'Diarrhea', 'Constipation'],
    symptomsUrdu: ['پیٹ میں درد', 'متلی', 'قے', 'اسہال', 'قبض'],
    path: 'M175 185 L225 185 L225 240 L175 240 Z',
  },
  {
    id: 'upper_back',
    name: 'Upper Back',
    nameUrdu: 'اوپری کمر',
    symptoms: ['Upper back pain', 'Shoulder pain', 'Muscle stiffness'],
    symptomsUrdu: ['اوپری کمر میں درد', 'کندھے میں درد', 'پٹھوں میں اکڑاؤ'],
    path: 'M170 115 L230 115 L230 180 L170 180 Z', // Back view
  },
  {
    id: 'lower_back',
    name: 'Lower Back',
    nameUrdu: 'نچلی کمر',
    symptoms: ['Lower back pain', 'Back stiffness', 'Sciatica'],
    symptomsUrdu: ['نچلی کمر میں درد', 'کمر میں اکڑاؤ', 'سائٹیکا'],
    path: 'M175 185 L225 185 L225 240 L175 240 Z', // Back view
  },
  {
    id: 'arms',
    name: 'Arms/Hands',
    nameUrdu: 'بازو/ہاتھ',
    symptoms: ['Arm pain', 'Hand numbness', 'Joint pain', 'Weakness'],
    symptomsUrdu: ['بازو میں درد', 'ہاتھ کا بے حسی', 'جوڑوں میں درد', 'کمزوری'],
    path: 'M140 120 L165 120 L165 220 L140 220 Z M235 120 L260 120 L260 220 L235 220 Z',
  },
  {
    id: 'legs',
    name: 'Legs/Feet',
    nameUrdu: 'ٹانگیں/پاؤں',
    symptoms: ['Leg pain', 'Foot pain', 'Swelling', 'Cramps', 'Numbness'],
    symptomsUrdu: ['ٹانگ میں درد', 'پاؤں میں درد', 'سوجن', 'کھچاؤ', 'بے حسی'],
    path: 'M180 245 L195 245 L195 350 L180 350 Z M205 245 L220 245 L220 350 L205 350 Z',
  },
];

export default function BodyMap({ onSymptomSelect, language }: BodyMapProps) {
  const [view, setView] = useState<'front' | 'back'>('front');
  const [selectedRegion, setSelectedRegion] = useState<string | null>(null);
  const [hoveredRegion, setHoveredRegion] = useState<string | null>(null);

  const isUrdu = language === 'ur';

  const handleRegionClick = (regionId: string) => {
    setSelectedRegion(regionId === selectedRegion ? null : regionId);
  };

  const handleSymptomClick = (symptom: string) => {
    onSymptomSelect(symptom);
    setSelectedRegion(null);
  };

  const getRegionColor = (regionId: string) => {
    if (selectedRegion === regionId) return '#0D9488';
    if (hoveredRegion === regionId) return '#14B8A6';
    return '#E2E8F0';
  };

  const selectedRegionData = BODY_REGIONS.find(r => r.id === selectedRegion);

  return (
    <div className="bg-white rounded-xl border border-[#E2E8F0] p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-[16px] font-bold text-[#0F172A]">
          {isUrdu ? 'علاقہ کے لحاظ سے علامات' : 'Find Symptoms by Body Region'}
        </h3>
        <div className="flex gap-2">
          <button
            onClick={() => setView('front')}
            className={`px-3 py-1.5 rounded-lg text-[13px] font-semibold transition-all ${
              view === 'front'
                ? 'bg-[#0D9488] text-white'
                : 'bg-[#F1F5F9] text-[#475569] hover:bg-[#E2E8F0]'
            }`}
          >
            {isUrdu ? 'سامنے' : 'Front'}
          </button>
          <button
            onClick={() => setView('back')}
            className={`px-3 py-1.5 rounded-lg text-[13px] font-semibold transition-all ${
              view === 'back'
                ? 'bg-[#0D9488] text-white'
                : 'bg-[#F1F5F9] text-[#475569] hover:bg-[#E2E8F0]'
            }`}
          >
            {isUrdu ? 'پیچھے' : 'Back'}
          </button>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        {/* Body Diagram */}
        <div className="flex items-center justify-center bg-gradient-to-b from-[#F8FAFC] to-[#F0FDFA] rounded-lg p-6">
          <svg viewBox="0 0 400 400" className="w-full max-w-[280px] h-auto">
            {/* Body outline - Clean human silhouette */}
            <g>
              {view === 'front' ? (
                <>
                  {/* Head - Smooth ellipse */}
                  <ellipse
                    cx="200"
                    cy="50"
                    rx="32"
                    ry="38"
                    fill={getRegionColor('head')}
                    stroke="#94A3B8"
                    strokeWidth="2.5"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('head')}
                    onMouseEnter={() => setHoveredRegion('head')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />
                  
                  {/* Face/Eyes - Rounded rectangle */}
                  <rect
                    x="178"
                    y="68"
                    width="44"
                    height="22"
                    rx="8"
                    fill={getRegionColor('face')}
                    stroke="#94A3B8"
                    strokeWidth="2"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('face')}
                    onMouseEnter={() => setHoveredRegion('face')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />

                  {/* Neck - Smooth trapezoid shape */}
                  <path
                    d="M 188 92 L 212 92 L 208 112 L 192 112 Z"
                    fill={getRegionColor('throat')}
                    stroke="#94A3B8"
                    strokeWidth="2"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('throat')}
                    onMouseEnter={() => setHoveredRegion('throat')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />

                  {/* Chest - Anatomically curved */}
                  <path
                    d="M 168 115 Q 160 115 160 125 L 160 165 Q 160 175 168 178 L 232 178 Q 240 175 240 165 L 240 125 Q 240 115 232 115 L 168 115 Z"
                    fill={getRegionColor('chest')}
                    stroke="#94A3B8"
                    strokeWidth="2.5"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('chest')}
                    onMouseEnter={() => setHoveredRegion('chest')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />

                  {/* Abdomen - Narrower, natural taper */}
                  <path
                    d="M 172 182 Q 170 182 170 190 L 172 230 Q 172 238 180 240 L 220 240 Q 228 238 228 230 L 230 190 Q 230 182 228 182 L 172 182 Z"
                    fill={getRegionColor('abdomen')}
                    stroke="#94A3B8"
                    strokeWidth="2.5"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('abdomen')}
                    onMouseEnter={() => setHoveredRegion('abdomen')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />

                  {/* Arms - Curved, natural looking */}
                  <path
                    d="M 135 122 Q 132 122 130 125 L 128 210 Q 128 220 135 220 L 155 220 Q 160 218 160 210 L 162 125 Q 162 118 155 118 L 135 122 Z"
                    fill={getRegionColor('arms')}
                    stroke="#94A3B8"
                    strokeWidth="2"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('arms')}
                    onMouseEnter={() => setHoveredRegion('arms')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />
                  <path
                    d="M 265 122 Q 268 122 270 125 L 272 210 Q 272 220 265 220 L 245 220 Q 240 218 240 210 L 238 125 Q 238 118 245 118 L 265 122 Z"
                    fill={getRegionColor('arms')}
                    stroke="#94A3B8"
                    strokeWidth="2"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('arms')}
                    onMouseEnter={() => setHoveredRegion('arms')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />

                  {/* Legs - Anatomically curved */}
                  <path
                    d="M 180 245 Q 178 245 178 250 L 176 340 Q 176 350 183 350 L 193 350 Q 198 348 198 340 L 200 250 Q 200 245 195 245 L 180 245 Z"
                    fill={getRegionColor('legs')}
                    stroke="#94A3B8"
                    strokeWidth="2"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('legs')}
                    onMouseEnter={() => setHoveredRegion('legs')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />
                  <path
                    d="M 220 245 Q 222 245 222 250 L 224 340 Q 224 350 217 350 L 207 350 Q 202 348 202 340 L 200 250 Q 200 245 205 245 L 220 245 Z"
                    fill={getRegionColor('legs')}
                    stroke="#94A3B8"
                    strokeWidth="2"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('legs')}
                    onMouseEnter={() => setHoveredRegion('legs')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />
                </>
              ) : (
                <>
                  {/* Back view */}
                  {/* Head */}
                  <ellipse
                    cx="200"
                    cy="50"
                    rx="32"
                    ry="38"
                    fill={getRegionColor('head')}
                    stroke="#94A3B8"
                    strokeWidth="2.5"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('head')}
                    onMouseEnter={() => setHoveredRegion('head')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />

                  {/* Upper Back - Natural shoulder curve */}
                  <path
                    d="M 168 95 Q 160 95 160 105 L 160 165 Q 160 175 168 178 L 232 178 Q 240 175 240 165 L 240 105 Q 240 95 232 95 L 168 95 Z"
                    fill={getRegionColor('upper_back')}
                    stroke="#94A3B8"
                    strokeWidth="2.5"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('upper_back')}
                    onMouseEnter={() => setHoveredRegion('upper_back')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />

                  {/* Lower Back */}
                  <path
                    d="M 172 182 Q 170 182 170 190 L 172 230 Q 172 238 180 240 L 220 240 Q 228 238 228 230 L 230 190 Q 230 182 228 182 L 172 182 Z"
                    fill={getRegionColor('lower_back')}
                    stroke="#94A3B8"
                    strokeWidth="2.5"
                    className="cursor-pointer transition-all hover:opacity-80"
                    onClick={() => handleRegionClick('lower_back')}
                    onMouseEnter={() => setHoveredRegion('lower_back')}
                    onMouseLeave={() => setHoveredRegion(null)}
                  />
                </>
              )}
            </g>
          </svg>
        </div>

        {/* Symptom Selection Panel */}
        <div className="flex flex-col">
          {selectedRegionData ? (
            <div className="bg-[#F0FDFA] rounded-lg p-4 border border-[#CCFBF1]">
              <h4 className="text-[14px] font-bold text-[#0D9488] mb-3">
                {isUrdu ? selectedRegionData.nameUrdu : selectedRegionData.name}
              </h4>
              <p className="text-[12px] text-[#475569] mb-3">
                {isUrdu 
                  ? 'علامت منتخب کرنے کے لیے کلک کریں:'
                  : 'Click a symptom to add it:'}
              </p>
              <div className="space-y-2">
                {(isUrdu ? selectedRegionData.symptomsUrdu : selectedRegionData.symptoms).map((symptom, idx) => {
                  const englishSymptom = selectedRegionData.symptoms[idx];
                  return (
                    <button
                      key={englishSymptom}
                      onClick={() => handleSymptomClick(englishSymptom)}
                      className="w-full text-left px-3 py-2 bg-white hover:bg-[#CCFBF1] text-[#0F172A] text-[13px] font-medium rounded-lg border border-[#CCFBF1] hover:border-[#0D9488] transition-all"
                    >
                      {symptom}
                    </button>
                  );
                })}
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-full text-center p-6 bg-[#F8FAFC] rounded-lg border-2 border-dashed border-[#CBD5E1]">
              <svg className="w-12 h-12 text-[#94A3B8] mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 11.5V14m0-2.5v-6a1.5 1.5 0 113 0m-3 6a1.5 1.5 0 00-3 0v2a7.5 7.5 0 0015 0v-5a1.5 1.5 0 00-3 0m-6-3V11m0-5.5v-1a1.5 1.5 0 013 0v1m0 0V11m0-5.5a1.5 1.5 0 013 0v3m0 0V11" />
              </svg>
              <p className="text-[13px] text-[#64748B] font-medium">
                {isUrdu 
                  ? 'جسم کے کسی حصے پر کلک کریں'
                  : 'Click on a body region to see common symptoms'}
              </p>
            </div>
          )}

          <div className="mt-4 p-3 bg-[#FFFBEB] border border-[#FDE68A] rounded-lg">
            <p className="text-[11px] text-[#78350F] leading-relaxed">
              {isUrdu
                ? 'نوٹ: یہ عام علامات ہیں۔ اگر آپ کو مخصوص علامات ہیں تو انہیں براہ راست ٹائپ کریں۔'
                : 'Note: These are common symptoms. For specific symptoms, type them directly in the search box.'}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
