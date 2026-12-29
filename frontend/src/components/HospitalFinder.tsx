'use client';

interface HospitalFinderProps {
  city: string;
  recommendedSpecialist?: string | null;
  language: 'en' | 'ur';
}

const translations = {
  en: {
    title: 'Find Nearby Healthcare',
    emergencyHospitals: 'Emergency Hospitals',
    pharmacies: 'Pharmacies',
    diagnosticLabs: 'Diagnostic Labs',
    findSpecialist: 'Find {specialist}',
    openMaps: 'Open in Google Maps',
    noSpecialist: 'No specialist recommended',
  },
  ur: {
    title: 'قریبی صحت کی سہولیات',
    emergencyHospitals: 'ایمرجنسی ہسپتال',
    pharmacies: 'فارمیسی',
    diagnosticLabs: 'تشخیصی لیبارٹری',
    findSpecialist: '{specialist} تلاش کریں',
    openMaps: 'Google Maps میں کھولیں',
    noSpecialist: 'کوئی ماہر تجویز نہیں',
  },
};

const specialistUrduMap: Record<string, string> = {
  'Cardiologist': 'ماہر قلب',
  'Pulmonologist': 'ماہر پھیپھڑے',
  'Gastroenterologist': 'ماہر معدہ',
  'Neurologist': 'ماہر اعصاب',
  'Dermatologist': 'ماہر جلد',
  'ENT Specialist': 'کان، ناک، گلے کا ماہر',
  'Orthopedic Specialist': 'ماہر ہڈیاں',
  'Endocrinologist': 'ماہر غدود',
  'Nephrologist': 'ماہر گردہ',
  'Ophthalmologist': 'ماہر آنکھ',
  'General Physician': 'عام ڈاکٹر',
};

export default function HospitalFinder({ city, recommendedSpecialist, language }: HospitalFinderProps) {
  const t = translations[language];
  const isUrdu = language === 'ur';

  const openGoogleMaps = (searchQuery: string) => {
    const encodedQuery = encodeURIComponent(searchQuery);
    window.open(`https://www.google.com/maps/search/${encodedQuery}`, '_blank', 'noopener,noreferrer');
  };

  const healthcareOptions = [
    {
      id: 'emergency',
      icon: '🚨',
      label: t.emergencyHospitals,
      color: 'from-red-50 to-red-100 border-red-200 hover:border-red-300',
      textColor: 'text-red-700',
      query: `emergency hospital in ${city} Pakistan`,
    },
    {
      id: 'pharmacy',
      icon: '💊',
      label: t.pharmacies,
      color: 'from-purple-50 to-purple-100 border-purple-200 hover:border-purple-300',
      textColor: 'text-purple-700',
      query: `pharmacy in ${city} Pakistan`,
    },
    {
      id: 'lab',
      icon: '🔬',
      label: t.diagnosticLabs,
      color: 'from-blue-50 to-blue-100 border-blue-200 hover:border-blue-300',
      textColor: 'text-blue-700',
      query: `diagnostic laboratory in ${city} Pakistan`,
    },
  ];

  return (
    <div className="bg-white rounded-xl border border-[#E2E8F0] p-5 shadow-sm">
      <div className="flex items-center gap-2 mb-4">
        <svg className="w-5 h-5 text-[#0D9488]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
        </svg>
        <h3 className="text-[16px] font-bold text-[#0F172A]">{t.title}</h3>
        <span className="text-[12px] text-[#64748B] font-medium ml-1">📍 {city}</span>
      </div>

      <div className="space-y-3">
        {/* Recommended Specialist (if available) */}
        {recommendedSpecialist && (
          <button
            onClick={() => openGoogleMaps(`${recommendedSpecialist} in ${city} Pakistan`)}
            className="w-full text-left p-4 rounded-lg border-2 bg-gradient-to-r from-teal-50 to-emerald-50 border-teal-200 hover:border-teal-300 transition-all group"
          >
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <span className="text-[24px]">👨‍⚕️</span>
                <div>
                  <p className="text-[13px] font-bold text-teal-700">
                    {isUrdu 
                      ? t.findSpecialist.replace('{specialist}', specialistUrduMap[recommendedSpecialist] || recommendedSpecialist)
                      : t.findSpecialist.replace('{specialist}', recommendedSpecialist)}
                  </p>
                  <p className="text-[11px] text-teal-600 mt-0.5">
                    {t.openMaps}
                  </p>
                </div>
              </div>
              <svg className="w-5 h-5 text-teal-600 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
              </svg>
            </div>
          </button>
        )}

        {/* Other Healthcare Options */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {healthcareOptions.map((option) => (
            <button
              key={option.id}
              onClick={() => openGoogleMaps(option.query)}
              className={`p-3 rounded-lg border-2 bg-gradient-to-r ${option.color} transition-all group text-left`}
            >
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="text-[20px] block mb-1">{option.icon}</span>
                  <p className={`text-[12px] font-bold ${option.textColor} leading-tight`}>
                    {option.label}
                  </p>
                </div>
                <svg className="w-4 h-4 text-gray-500 group-hover:translate-x-0.5 transition-transform flex-shrink-0 mt-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                </svg>
              </div>
            </button>
          ))}
        </div>
      </div>

      <div className="mt-4 p-3 bg-[#F0FDFA] border border-[#CCFBF1] rounded-lg">
        <p className="text-[11px] text-[#0D9488] leading-relaxed">
          {isUrdu 
            ? '💡 نوٹ: Google Maps آپ کو قریبی تصدیق شدہ ہسپتالوں، فارمیسیوں اور لیبارٹریوں کی فہرست دکھائے گا۔'
            : '💡 Note: Google Maps will show you verified nearby hospitals, pharmacies, and labs with real-time information.'}
        </p>
      </div>
    </div>
  );
}
