export const menuPages = {
  financeAX: {
    path: '/solutions/finance-ax',
    section: 'menuAi',
    title: 'financeAX',
    description: 'financeAXDescription',
  },
  productionAX: {
    path: '/solutions/production-ax',
    section: 'menuAi',
    title: 'productionAX',
    description: 'productionAXDescription',
  },
  semiconductorAX: {
    path: '/solutions/semiconductor-ax',
    section: 'menuAi',
    title: 'semiconductorAX',
    description: 'semiconductorAXDescription',
  },
  pharmaAX: {
    path: '/solutions/pharma-ax',
    section: 'menuAi',
    title: 'pharmaAX',
    description: 'pharmaAXDescription',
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
  caseStudies: {
    path: '/insights/case-studies',
    section: 'menuInsights',
    title: 'caseStudies',
    description: 'caseStudiesDescription',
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
    links: ['technology', 'caseStudies', 'resources'],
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
