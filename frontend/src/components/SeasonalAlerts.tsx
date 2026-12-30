'use client';

import { useState } from 'react';

interface SeasonalAlertsProps {
  language: 'en' | 'ur';
}

interface SeasonalAlert {
  id: string;
  season: string;
  seasonUrdu: string;
  icon: string;
  title: string;
  titleUrdu: string;
  description: string;
  descriptionUrdu: string;
  tips: string[];
  tipsUrdu: string[];
  color: string;
  borderColor: string;
  bgColor: string;
}

const seasonalAlerts: SeasonalAlert[] = [
  {
    id: 'dengue',
    season: 'Monsoon / Post-Monsoon (Jul-Nov)',
    seasonUrdu: 'مون سون / مون سون کے بعد (جولائی - نومبر)',
    icon: '🦟',
    title: 'Dengue Fever Alert',
    titleUrdu: 'ڈینگی بخار الرٹ',
    description: 'Dengue fever is a serious mosquito-borne viral disease common during and after monsoon season in Pakistan, especially in urban areas.',
    descriptionUrdu: 'ڈینگی بخار ایک سنگین بیماری ہے جو مچھر کے کاٹنے سے پھیلتی ہے، خاص طور پر مون سون کے دوران اور بعد میں پاکستان میں عام ہے۔',
    tips: [
      'Remove stagnant water from containers, pots, and tires',
      'Use mosquito nets and repellents',
      'Wear long-sleeved clothing',
      'Seek immediate medical care if fever, severe headache, or rash appears',
      'Keep surroundings clean and dry',
    ],
    tipsUrdu: [
      'برتنوں، گملوں اور ٹائروں سے کھڑا پانی نکالیں',
      'مچھر دانی اور مچھر بھگانے والی کریم استعمال کریں',
      'لمبی آستین کے کپڑے پہنیں',
      'بخار، شدید سر درد یا خارش ہونے پر فوری ڈاکٹر سے رجوع کریں',
      'ارد گرد کو صاف اور خشک رکھیں',
    ],
    color: 'text-red-700',
    borderColor: 'border-red-300',
    bgColor: 'bg-red-50',
  },
  {
    id: 'smog',
    season: 'Winter (Nov-Feb)',
    seasonUrdu: 'سردیاں (نومبر - فروری)',
    icon: '😷',
    title: 'Smog & Air Quality Alert',
    titleUrdu: 'سموگ اور فضائی آلودگی الرٹ',
    description: 'Punjab and urban areas experience severe smog during winter months, causing respiratory issues and reduced visibility.',
    descriptionUrdu: 'پنجاب اور شہری علاقوں میں سردیوں میں شدید سموگ ہوتی ہے جو سانس کی تکلیف اور کم نظر آنے کا سبب بنتی ہے۔',
    tips: [
      'Wear N95 masks when outdoors',
      'Avoid outdoor exercise during peak smog hours',
      'Keep windows closed during morning and evening',
      'Use air purifiers indoors if possible',
      'Stay hydrated and monitor air quality index (AQI)',
    ],
    tipsUrdu: [
      'باہر جاتے وقت N95 ماسک پہنیں',
      'سموگ کے وقت باہر ورزش سے گریز کریں',
      'صبح اور شام کو کھڑکیاں بند رکھیں',
      'ممکن ہو تو گھر میں ایئر پیوریفائر استعمال کریں',
      'پانی پیتے رہیں اور ہوا کی کوالٹی چیک کریں',
    ],
    color: 'text-gray-700',
    borderColor: 'border-gray-300',
    bgColor: 'bg-gray-50',
  },
  {
    id: 'heatwave',
    season: 'Summer (May-Aug)',
    seasonUrdu: 'گرمیاں (مئی - اگست)',
    icon: '☀️',
    title: 'Heatwave & Heatstroke Warning',
    titleUrdu: 'گرمی کی لہر اور لو لگنے کی وارننگ',
    description: 'Pakistan experiences extreme heat during summer, especially in Sindh and Punjab, leading to heatstroke and dehydration risks.',
    descriptionUrdu: 'پاکستان میں گرمیوں میں شدید گرمی ہوتی ہے، خاص طور پر سندھ اور پنجاب میں، جو لو لگنے اور پانی کی کمی کا سبب بنتی ہے۔',
    tips: [
      'Drink plenty of water throughout the day',
      'Avoid direct sun exposure between 11 AM - 4 PM',
      'Wear light-colored, loose cotton clothing',
      'Use ORS (oral rehydration salts) if feeling dizzy',
      'Recognize heatstroke symptoms: high fever, confusion, rapid pulse',
    ],
    tipsUrdu: [
      'دن بھر خوب پانی پئیں',
      'صبح 11 بجے سے شام 4 بجے تک دھوپ میں نہ نکلیں',
      'ہلکے رنگ کے، ڈھیلے سوتی کپڑے پہنیں',
      'چکر آنے پر ORS استعمال کریں',
      'لو کی علامات پہچانیں: تیز بخار، الجھن، تیز دھڑکن',
    ],
    color: 'text-orange-700',
    borderColor: 'border-orange-300',
    bgColor: 'bg-orange-50',
  },
  {
    id: 'flu',
    season: 'Seasonal Changes (All Year)',
    seasonUrdu: 'موسمی تبدیلیاں (سال بھر)',
    icon: '🤧',
    title: 'Seasonal Flu & Malaria',
    titleUrdu: 'موسمی فلو اور ملیریا',
    description: 'Seasonal flu and malaria are common throughout the year, especially during weather transitions and in rural/flood-affected areas.',
    descriptionUrdu: 'موسمی فلو اور ملیریا سال بھر عام ہیں، خاص طور پر موسم کی تبدیلی اور دیہی/سیلاب زدہ علاقوں میں۔',
    tips: [
      'Get flu vaccination annually',
      'Practice good hygiene - wash hands frequently',
      'Cover nose and mouth when sneezing/coughing',
      'Use mosquito nets in malaria-prone areas',
      'Seek medical care for persistent fever or body aches',
    ],
    tipsUrdu: [
      'سالانہ فلو ویکسین لگوائیں',
      'ہاتھ کثرت سے دھوئیں',
      'چھینکتے یا کھانستے وقت منہ اور ناک ڈھانپیں',
      'ملیریا کے علاقوں میں مچھر دانی استعمال کریں',
      'مسلسل بخار یا بدن درد ہونے پر ڈاکٹر سے رجوع کریں',
    ],
    color: 'text-blue-700',
    borderColor: 'border-blue-300',
    bgColor: 'bg-blue-50',
  },
];

const translations = {
  en: {
    title: 'Pakistan Seasonal Health Alerts',
    subtitle: 'Stay informed about common seasonal health risks',
    showAll: 'Show All Alerts',
    showLess: 'Show Less',
    preventionTips: 'Prevention Tips',
    dismiss: 'Dismiss',
  },
  ur: {
    title: 'پاکستان موسمی صحت الرٹس',
    subtitle: 'موسمی صحت کے خطرات سے آگاہ رہیں',
    showAll: 'تمام الرٹس دیکھیں',
    showLess: 'کم دکھائیں',
    preventionTips: 'احتیاطی تدابیر',
    dismiss: 'بند کریں',
  },
};

export default function SeasonalAlerts({ language }: SeasonalAlertsProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [isDismissed, setIsDismissed] = useState(false);

  const t = translations[language];
  const isUrdu = language === 'ur';

  if (isDismissed) {
    return null;
  }

  // Get current month (1-12) to dynamically order alerts by seasonal relevance
  const currentMonth = new Date().getMonth() + 1; // JavaScript months are 0-indexed
  
  // Priority scoring based on Pakistan's seasons and current month
  const getPriority = (alertId: string): number => {
    switch (alertId) {
      case 'dengue':
        // Dengue: July-November (monsoon/post-monsoon)
        if (currentMonth >= 7 && currentMonth <= 11) return 10; // High priority in season
        return 3; // Lower priority out of season
      
      case 'smog':
        // Smog: November-February (winter)
        if (currentMonth === 11 || currentMonth === 12 || currentMonth === 1 || currentMonth === 2) return 10;
        return 2;
      
      case 'heatwave':
        // Heatwave: May-August (summer)
        if (currentMonth >= 5 && currentMonth <= 8) return 10;
        return 2;
      
      case 'flu':
        // Flu: Year-round but higher in transitional months
        if (currentMonth === 3 || currentMonth === 4 || currentMonth === 10 || currentMonth === 11) return 7;
        return 5; // Always somewhat relevant
      
      default:
        return 5;
    }
  };

  // Sort alerts by current seasonal relevance
  const sortedAlerts = [...seasonalAlerts].sort((a, b) => {
    return getPriority(b.id) - getPriority(a.id); // Descending order (highest priority first)
  });

  // Show only first 2 alerts when collapsed
  const displayedAlerts = isExpanded ? sortedAlerts : sortedAlerts.slice(0, 2);

  return (
    <div className="bg-gradient-to-r from-[#FFFBEB] to-[#FEF3C7] rounded-2xl border-2 border-[#FDE68A] p-5 shadow-sm">
      <div className="flex items-start justify-between gap-3 mb-4">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1">
            <span className="text-[20px]">⚠️</span>
            <h3 className="text-[17px] font-bold text-[#92400E]">{t.title}</h3>
          </div>
          <p className="text-[13px] text-[#78350F]">{t.subtitle}</p>
        </div>
        <button
          onClick={() => setIsDismissed(true)}
          className="text-[#78350F] hover:text-[#92400E] transition-colors p-1"
          title={t.dismiss}
        >
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <div className="space-y-3">
        {displayedAlerts.map((alert) => (
          <div
            key={alert.id}
            className={`${alert.bgColor} border-2 ${alert.borderColor} rounded-xl p-4 transition-all`}
          >
            <div className="flex items-start gap-3 mb-3">
              <span className="text-[28px] flex-shrink-0">{alert.icon}</span>
              <div className="flex-1 min-w-0">
                <div className="flex items-baseline gap-2 mb-1">
                  <h4 className={`text-[14px] font-bold ${alert.color}`}>
                    {isUrdu ? alert.titleUrdu : alert.title}
                  </h4>
                </div>
                <p className="text-[11px] text-gray-600 font-medium mb-2">
                  {isUrdu ? alert.seasonUrdu : alert.season}
                </p>
                <p className="text-[12px] text-gray-700 leading-relaxed mb-3">
                  {isUrdu ? alert.descriptionUrdu : alert.description}
                </p>

                <div className="bg-white/70 rounded-lg p-3 border border-gray-200">
                  <p className="text-[11px] font-bold text-gray-700 mb-2">
                    💡 {t.preventionTips}:
                  </p>
                  <ul className="space-y-1">
                    {(isUrdu ? alert.tipsUrdu : alert.tips).map((tip, idx) => (
                      <li key={idx} className="text-[11px] text-gray-600 leading-relaxed flex gap-2">
                        <span className="text-teal-600 font-bold flex-shrink-0">•</span>
                        <span>{tip}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {seasonalAlerts.length > 2 && (
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="mt-4 w-full px-4 py-2.5 bg-white hover:bg-[#FFFBEB] border-2 border-[#FDE68A] hover:border-[#FCD34D] text-[#92400E] text-[13px] font-semibold rounded-lg transition-all flex items-center justify-center gap-2"
        >
          {isExpanded ? t.showLess : t.showAll}
          <svg
            className={`w-4 h-4 transition-transform ${isExpanded ? 'rotate-180' : ''}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </button>
      )}
    </div>
  );
}
