export const menuPages = {
  solutions: {
    path: '/solutions',
    title: 'menuAi',
  },
  financeAX: {
    path: '/solutions/finance-ax',
    section: 'menuAi',
    title: 'financeAX',
    description: 'financeAXDescription',
    hero: { image: '/images/hero-finance.webp' },
  },
  productionAX: {
    path: '/solutions/production-ax',
    section: 'menuAi',
    title: 'productionAX',
    description: 'productionAXDescription',
    hero: {
      image: '/images/hero-manufacturing.jpg',
      kicker: 'productionHeroKicker',
      title: 'productionHeroTitle',
      subtitle: 'productionHeroSubtitle',
    },
    intro: {
      title: 'productionAboutTitle',
      lead: 'productionAboutLead',
      description: 'productionDefinitionDescription',
      imageAlt: 'productionFeatureImageAlt',
    },
    sections: [
      {
        title: 'productionServicesTitle',
        description: 'productionServicesDescription',
        subsections: [
          {
            title: 'productionPlanTitle',
            description: 'productionPlanDescription',
            pageKey: 'productionSchedule',
          },
          {
            title: 'productionLogisticsTitle',
            description: 'productionLogisticsDescription',
            pageKey: 'productionLogistics',
          },
        ],
      },
      {
        title: 'productionDataStandardizationTitle',
        description: 'productionDataStandardizationDescription',
        subsections: [
          {
            title: 'semanticTitle',
            description: 'semanticDescription',
          },
          {
            title: 'ontologyTitle',
            description: 'ontologyDescription',
          },
          {
            title: 'aasTitle',
            description: 'aasDescription',
          },
        ],
      },
    ],
  },
  productionSchedule: {
    path: '/solutions/production-ax/scheduling',
    section: 'productionAX',
    title: 'productionSchedulePageTitle',
    description: 'productionSchedulePageDescription',
    dashboard: true,
  },
  productionLogistics: {
    path: '/solutions/production-ax/logistics',
    section: 'productionAX',
    title: 'productionLogisticsPageTitle',
    description: 'productionLogisticsDescription',
    logisticsDashboard: true,
  },
  semiconductorAX: {
    path: '/solutions/semiconductor-ax',
    section: 'menuAi',
    title: 'semiconductorAX',
    description: 'semiconductorAXDescription',
    hero: { image: '/images/hero-semiconductor.webp' },
  },
  pharmaAX: {
    path: '/solutions/pharma-ax',
    section: 'menuAi',
    title: 'pharmaAX',
    description: 'pharmaAXDescription',
    hero: { image: '/images/hero-pharma.webp' },
  },
  manufacturing: {
    path: '/industries/manufacturing',
    section: 'menuIndustry',
    title: 'manufacturing',
    description: 'manufacturingDescription',
  },
  finance: {
    path: '/industries/finance',
    section: 'menuIndustry',
    title: 'finance',
    description: 'financeDescription',
  },
  semiconductor: {
    path: '/industries/semiconductors',
    section: 'menuIndustry',
    title: 'semiconductor',
    description: 'semiconductorDescription',
  },
  pharma: {
    path: '/industries/pharmaceuticals',
    section: 'menuIndustry',
    title: 'pharma',
    description: 'pharmaDescription',
  },
  technology: {
    path: '/insights/technology',
    section: 'menuInsights',
    title: 'technology',
    description: 'technologyDescription',
  },
  resources: {
    path: '/insights/resources',
    section: 'menuInsights',
    title: 'resources',
    description: 'resourcesDescription',
  },
  latestNews: {
    path: '/news/latest',
    section: 'menuNews',
    title: 'latestNews',
    description: 'latestNewsDescription',
  },
  events: {
    path: '/news/events',
    section: 'menuNews',
    title: 'events',
    description: 'eventsDescription',
  },
  companyOverview: {
    path: '/company/overview',
    section: 'menuCompany',
    title: 'companyOverview',
    description: 'companyOverviewDescription',
  },
  contact: {
    path: '/company/contact',
    section: 'menuCompany',
    title: 'contact',
    description: 'contactDescription',
  },
}

export const menuSections = [
  {
    id: 'ai',
    title: 'menuAi',
    links: ['financeAX', 'productionAX', 'semiconductorAX', 'pharmaAX'],
  },
  {
    id: 'industry',
    title: 'menuIndustry',
    links: ['manufacturing', 'finance', 'semiconductor', 'pharma'],
  },
  {
    id: 'insights',
    title: 'menuInsights',
    links: ['technology', 'resources'],
  },
  {
    id: 'news',
    title: 'menuNews',
    links: ['latestNews', 'events'],
  },
  {
    id: 'company',
    title: 'menuCompany',
    links: ['companyOverview', 'contact'],
  },
]
