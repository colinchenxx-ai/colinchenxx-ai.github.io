/* 个人资料 / Personal content
 * en = 英文，zh = 中文。两种语言分别填写；首次访问默认英文。
 * 修改引号内文字。新增条目时复制 { ... }，用英文逗号分隔。
 * 不需要的栏目填 []。链接留空时隐藏。换行写 \n。
 *
 * 经历 experience 有自己的页面：colinchenxx-ai.github.io/experience/
 *   主页只显示 period、title、subtitle、summary 和第一张照片，并带一个“查看详情”按钮；
 *   经历页显示全部内容：description、tags、photos。
 *   description 里以 • 开头的行显示成列表，“标题: 内容”或“标题：内容”中的标题会加粗。
 *   summary、tags、photos 都可以不写。新增一段经历：复制一整段 { period: … } 贴在前面或后面。
 */
window.PROFILE = {
  email: "",
  github: "https://github.com/colinchenxx-ai",
  /* 照片放在 images 文件夹。aboutPhoto 显示在 About Me 旁边；
     经历里的 photos 显示在该段经历下面，ratio = 宽 / 高。 */
  aboutPhoto: "images/about-colin.jpg",
  en: {
    aboutPhotoAlt: "Colin taking a mirror selfie in a denim shirt",
    name: "Colin Chen",
    role: "UBC Environmental Engineering Student",
    headline: "Environmental Engineering student at UBC, interested in lab analysis, data and maps.",
    about: "I'm an undergraduate in Environmental Engineering at the University of British Columbia (UBC), expected to graduate in 2029. I'm interested in how environmental quality is measured and communicated: from analysing samples in the lab to turning monitoring data into maps that people can read.\n\nIn the summer of 2026 I interned at the National Copper and Copper Product Quality Inspection and Testing Center in Jiangxi, China, running elemental analysis with ICP-AES and atomic absorption spectroscopy, determining copper content by electrogravimetry, and troubleshooting sample preparation. I also built an automated weekly GIS report on PM2.5 across Metro Vancouver. I'm currently studying fluid mechanics and material and energy balances.\n\nOutside of engineering, I enjoy singing, photography and travelling.",
    aboutFacts: [{label: "Vancouver", value: "Canada"}, {label: "Mandarin (native), English (fluent)"}],
    skills: ["ArcGIS", "MATLAB", "AutoCAD", "Excel (pivot tables, visualization)", "C", "ICP-AES", "Atomic absorption (AAS)", "LECO oxygen analysis", "Electrogravimetric analysis", "Materials testing", "English / Mandarin", "Singing", "Photography", "Travel", "Cats"],
    education: [{period: "Expected graduation 2029", title: "University of British Columbia", subtitle: "Bachelor of Applied Science · Environmental Engineering", description: "Relevant coursework: C, Engineering Chemistry, Calculus & Linear Algebra, Fluid Mechanics, Material and Energy Balances, Physics (Electromagnetism, Circuits, Statics)."}],
    experience: [{period: "June 2026 — August 2026", title: "National Copper and Copper Product Quality Inspection and Testing Center", subtitle: "Chemistry & Materials Testing Intern · Jiangxi, China",
      summary: "Elemental analysis of copper and copper alloys by AAS, ICP-AES and electrogravimetry, following national standards.",
      tags: ["AAS", "ICP-AES", "Electrogravimetry", "LECO", "Sample preparation"],
      description: "• Atomic absorption spectroscopy: operated an Agilent 240FS atomic absorption spectrometer (AAS) for elemental determination following GB/T 3884.18-2023.\n• Elemental analysis: ran ICP-AES on copper alloys and recycled materials following GB/T 5121.27-2008, including acid digestion, calibration and multi-element quantification.\n• Electrogravimetric analysis: determined copper content by electrolytic deposition, electrode drying and gravimetric measurement to evaluate the purity of industrial samples.\n• Troubleshooting: solved excessive foaming during acid digestion of furnace-ash samples through controlled settling and selective supernatant sampling, so instrumental analysis could follow the prescribed procedure.\n• Quality control: performed LECO oxygen analysis, specimen preparation and duplicate testing to check material quality and measurement consistency.",
      photos: [
        {src: "images/lab-instrument.jpg", ratio: 1.3333, caption: "The testing lab: an atomic absorption spectrometer and sample flasks"}
      ]}],
    projects: [{title: "Vancouver PM2.5 Weekly Report", category: "GIS · AUTOMATION / 2026", description: "An automated pipeline that fetches hourly PM2.5 from every Metro Vancouver monitoring station each week, flags unusual week-over-week absolute changes using seasonal pilot P95 thresholds, and publishes a GIS map report as a PDF.", url: "https://colinchenxx-ai.github.io/pm25/"}],
    contactNote: "Feel free to reach out on GitHub."
  },
  zh: {
    aboutPhotoAlt: "穿牛仔衬衫对镜自拍的陈昊哲",
    name: "陈昊哲",
    role: "UBC 环境工程本科生",
    headline: "UBC 环境工程专业学生。",
    about: "加拿大不列颠哥伦比亚大学（UBC）环境工程本科在读，预计 2029 年毕业。我关注环境质量是如何被测量和呈现的：从实验室里的样品分析，到把监测数据做成人人都看得懂的地图。\n\n2026 年夏天，我在江西的国家铜及铜产品检验检测中心实习，使用 ICP-AES 和原子吸收光谱进行元素分析，用电解重量法测定铜含量，并参与解决样品前处理中的问题。课外，我做了一个每周自动更新的温哥华 PM2.5 GIS 报告。目前正在学习流体力学与物料和能量衡算。\n\n学习之外，我喜欢唱歌、摄影和旅行。",
    aboutFacts: [{label: "温哥华", value: "加拿大"}, {label: "中文（母语），英文（流利）"}],
    skills: ["ArcGIS", "MATLAB", "AutoCAD", "Excel（数据透视表、可视化）", "C 语言", "ICP-AES", "原子吸收光谱（AAS）", "LECO 氧分析", "电解重量分析", "材料检测", "英语 / 普通话", "唱歌", "摄影", "旅游", "猫"],
    education: [{period: "预计 2029 年毕业", title: "不列颠哥伦比亚大学（UBC）", subtitle: "应用科学学士 · 环境工程", description: "相关课程：C 语言、工程化学、微积分与线性代数、流体力学、物料与能量衡算、物理（电磁学、电路、静力学）。"}],
    experience: [{period: "2026 年 6 月 — 2026 年 8 月", title: "国家铜及铜产品检验检测中心", subtitle: "化学与材料检测实习生 · 中国江西",
      summary: "按国家标准，用原子吸收光谱、ICP-AES 和电解重量法分析铜及铜合金中的元素。",
      tags: ["原子吸收光谱", "ICP-AES", "电解重量法", "LECO 氧分析", "样品前处理"],
      description: "• 原子吸收光谱分析：按照 GB/T 3884.18-2023 标准，使用 Agilent 240FS 原子吸收光谱仪（AAS）进行元素测定。\n• 元素分析：按照 GB/T 5121.27-2008 标准，用 ICP-AES 检测铜合金和再生材料，包括酸消解、校准和多元素定量。\n• 电解重量分析：通过电解沉积、电极干燥和称重测定铜含量，评估工业样品的铜纯度。\n• 问题排查：针对炉灰样品酸消解时泡沫过多的问题，采用控制静置和选择性取上清液的方法，使后续仪器分析能按规定流程进行。\n• 质量控制：进行 LECO 氧分析、制样和平行样测试，评估铜材料质量和测量结果的一致性。",
      photos: [
        {src: "images/lab-instrument.jpg", ratio: 1.3333, caption: "检测实验室：原子吸收光谱仪和样品容量瓶"}
      ]}],
    projects: [{title: "温哥华 PM2.5 周报", category: "GIS · 自动化 / 2026", description: "每周自动抓取 Metro Vancouver 全部监测站的逐小时 PM2.5 数据，依据季节性 P95 试行阈值标出周均值异常变化的站点，并生成 GIS 地图 PDF 报告发布到网站。", url: "https://colinchenxx-ai.github.io/pm25/"}],
    contactNote: "欢迎通过 GitHub 与我交流。"
  }
};
