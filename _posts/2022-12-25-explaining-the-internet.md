---
layout: post
lang: en
ref: gioi-thieu-ve-internet
author: Ming Chen
title: "Explaining the Internet"
topics: [backend-production]
image: https://img.mingchen.id.vn/images/99e1d6fa3fa4ab3fe4479580d1b222d4fb985c32ef88335e7dde5cb069ee942b.jpg
description: "What the Internet is and how it works — the last mile, data centers and the backbone — plus applications like the web and email."
---

>The Internet is the most popular computer network in the world. It started as an academic research project in 1969 and grew into a global commercial network in the 1990s. ![Portrait of Al Gore](https://img.mingchen.id.vn/images/99e1d6fa3fa4ab3fe4479580d1b222d4fb985c32ef88335e7dde5cb069ee942b.jpg "Photo: official portrait, public domain"){: width="960" height="1200" }

*Updated October 2026: figures refreshed; sources listed at the end. This post adapts a 2014 Vox explainer (credited below); passages describing the 2014 landscape are kept as history and marked as such.*

## What is the Internet?

The Internet is the most popular computer network in the world. It started as an academic research project in 1969 and grew into a global commercial network in the 1990s. Today it is used by about 6 billion people — roughly three-quarters of humanity (ITU, 2025).

The Internet is remarkable for its decentralization. Nobody owns the Internet or controls who can connect to it. Instead, thousands of different organizations operate their own networks and negotiate voluntary interconnection agreements.

Most people access Internet content with a web browser. Indeed, the web has become so popular that many people wrongly treat the Internet and the web as synonyms. But in reality the web is just one of many Internet applications. Other popular Internet applications include email and BitTorrent.

## Where is the Internet?

The Internet has 3 basic parts:

1) The "last mile" is the part of the Internet that connects homes and small businesses to the Internet. When this piece was first written in 2014, about 60% of residential Internet connections in the US ran over cable TV networks like Comcast and Time Warner Cable, with fiber from Verizon's FiOS or AT&T's U-verse covering much of the rest. That landscape has shifted: Time Warner Cable became part of Charter (Spectrum) in 2016, and AT&T retired the U-verse brand name. As of mid-2025, just over half of US fixed connections still use cable (coaxial) networks such as Comcast Xfinity and Charter Spectrum, while nearly 3 in 10 run over fiber to the home such as AT&T Fiber and Verizon Fios — and the old copper DSL lines keep shrinking toward zero (FCC, 2025).
The last mile also includes the towers that let people access the Internet from their mobile phones. Wireless Internet service accounts for a large and growing share of all Internet use.
![Diagram of the last-mile connection from your home to the carrier](https://img.mingchen.id.vn/images/42957eecf0b3c2977174979990c47e53f3fc6bfcee9059de522912c8d2daa057.jpg){: width="1200" height="800" }

2) Data centers are rooms full of servers that store user data and host online applications and content. Some are owned by large companies like Google and Meta. Others are commercial facilities serving many smaller websites. Data centers have very fast Internet connections, so they can serve many users at the same time. Data centers can sit anywhere in the world, but they are often placed in remote regions where land and electricity are cheap. For example, Google, Meta and Microsoft have all built sprawling data centers in Iowa.
![Illustration of server racks inside a data center](https://img.mingchen.id.vn/images/68c2e5dbd3e77e964dd76ecb032d9fc8a53ba129f4a90e1716c2e839746d56a5.jpg){: width="1200" height="800" }

3) The Internet backbone consists of long-distance networks, mostly over fiber-optic cable, carrying data between data centers and consumers. The backbone market is highly competitive. Backbone providers typically connect their networks at Internet exchange points, usually located in large cities. Establishing a presence at an IXP makes it much easier for backbone providers to improve their connectivity with one another.
![Diagram of the fiber backbone connecting data centers through exchange points](https://img.mingchen.id.vn/images/0a12271af56942662864a2417a5e0733d36a1448e77d19db6a5e521f875a5b79.jpg){: width="1200" height="800" }

## Who created the Internet?

The Internet began as ARPANET, an academic research network funded by the military's Advanced Research Projects Agency (ARPA, now DARPA). The project was led by Bob Taylor, an ARPA administrator, and the network was built by the consulting firm Bolt, Beranek and Newman. It went live in 1969.

In 1973, software engineers Vint Cerf and Bob Kahn started working on the next generation of networking standards for ARPANET. These standards, called TCP/IP, became the foundation of the modern Internet; ARPANET switched to TCP/IP on January 1, 1983.
<figure class="post-figure">
<img src="https://img.mingchen.id.vn/images/917809035354faba021787429f4d3a3a2c1a58bac21c32edfe9aa6e8dcd66863.jpg" alt="Vint Cerf and Bob Kahn receiving the Medal of Freedom" width="515" height="328">
<figcaption>Photo: White House, public domain</figcaption>
</figure>
In the 1980s, funding for the Internet shifted from the military to the National Science Foundation (NSF). The NSF funded the long-distance networks that served as the Internet's backbone from 1981 to 1994. In 1994, the Clinton administration handed control of the Internet backbone to the private sector. It has been privately operated and funded ever since.

## Did Al Gore (the 45th US Vice President) invent the Internet?

Former Vice President Al Gore is often quoted as claiming credit for inventing the Internet. But what he actually said in a 1999 CNN interview was "I took the initiative in creating the Internet." Gore was widely mocked for this claim. But the people who invented the Internet — TCP/IP designers Bob Kahn and Vint Cerf — wrote in his defense in 2000. They argued that Gore was "the first political leader to recognize the importance of the Internet and to promote and support its development."
<figure class="post-figure">
<img src="https://img.mingchen.id.vn/images/99e1d6fa3fa4ab3fe4479580d1b222d4fb985c32ef88335e7dde5cb069ee942b.jpg" alt="Portrait of Al Gore" width="960" height="1200">
<figcaption>Photo: official portrait, public domain</figcaption>
</figure>
"As far back as the 1970s Congressman Gore promoted the idea of high-speed telecommunications," the pair wrote. "As a Senator in the 1980s, Gore urged government agencies to consolidate what were then dozens of different and unconnected networks into an 'inter-agency network'." One of the main vehicles was to spread the Internet beyond the field of computer science.

## Who runs the Internet?

Nobody runs the Internet. It is organized as a decentralized network of networks. Thousands of companies, schools, governments and other entities operate their own networks and exchange traffic with one another based on voluntary interconnection agreements.
The shared technical standards that make the Internet work are managed by an organization called the Internet Engineering Task Force (IETF). The IETF is an open organization; anyone is free to attend meetings, propose new standards and suggest changes to existing ones. Nobody is forced to adopt IETF-endorsed standards, but the IETF's consensus-based decision process helps ensure its recommendations are usually accepted by the Internet community.
![Illustration of how the IETF builds open standards](https://img.mingchen.id.vn/images/d931d2e9e514b648334eccd52866680f1354f863d1543b8248c7142b36330596.jpg){: width="1200" height="800" }
The Internet Corporation for Assigned Names and Numbers (ICANN) is sometimes described as responsible for Internet governance. As its name suggests, ICANN is responsible for distributing domain names (like mingchen.id.vn) and IP addresses. But ICANN does not control who can connect to the Internet or what kind of information may be sent over it.
![Illustration of ICANN's role coordinating domain names and IP addresses](https://img.mingchen.id.vn/images/6ec6f874b5e7a61c86eaadc30fcdef04757e7b5961742cb6852a9afa1234ba3a.jpg){: width="1200" height="800" }

## What is an IP address?

Internet Protocol addresses are the numbers computers use to identify one another on the Internet. For example, the IP address of vox.com is 216.146.46.10. ICANN's division called the Internet Assigned Numbers Authority is responsible for distributing IP addresses so that two different organizations never use the same address.
![Illustration of how to look up an IP address on a computer](https://img.mingchen.id.vn/images/7cbb0336ddc030c386d85e2d89ad4576edfb67fd72783440630d34698f648207.jpg){: width="1200" height="800" }

## What is IPv6?

![Diagram of the IPv6 address structure](https://img.mingchen.id.vn/images/0777ca20d26b79d3ebb5d51cb561e0178ac1e37ed6241b6b8320592426817bfd.jpg){: width="1200" height="800" }
The current Internet standard, called IPv4, allows only about 4 billion IP addresses. That seemed like a huge number in the 1970s, but today the supply of IPv4 addresses is nearly exhausted.

So Internet engineers developed a new standard called IPv6. IPv6 allows an astonishing number of unique addresses — the exact figure is 39 digits long — ensuring the world will never run out again.

At first, the transition to IPv6 was slow. The technical work on the standard was finished in the 1990s, but the Internet community faced a serious chicken-and-egg problem: as long as most people used IPv4, there was little incentive for anyone to switch to IPv6.

But as IPv4 addresses grew scarce, IPv6 adoption accelerated. The share of users connecting to Google over IPv6 rose from 1% in early 2013 to 6% by mid-2015 — and kept climbing until, in March 2026, about half of Google users connected over IPv6 for the first time (Google, 2026).

## How does wireless Internet work?

In the early years, Internet access traveled over physical cables. But recently, wireless Internet access has become increasingly popular.

There are two basic kinds of wireless Internet access: Wi-Fi and cellular. Wi-Fi networks are relatively simple. Anyone can buy Wi-Fi networking gear to provide Internet access in a home or business. Wi-Fi networks use unlicensed spectrum: electromagnetic frequencies available for anyone to use for free. To stop neighbors' networks from interfering with each other, there are strict limits on the power (range) of Wi-Fi networks.
![Diagram of a home Wi-Fi network](https://img.mingchen.id.vn/images/1d012bd5c4508d3a98efb31bd463946dbd150730c37a0cd848fb12a3ee0f0f7c.jpg){: width="1200" height="800" }

Cellular networks are more centralized. They work by dividing the service area into cells. In the most crowded areas, cells can be as small as a city block; in rural areas a cell can stretch for miles. Each cell has a tower at its center serving the devices in it. When a device moves from one cell to another, the network automatically hands the device from one tower to the next, letting users keep communicating without interruption.
![Diagram of a cellular network divided into cells](https://img.mingchen.id.vn/images/141a04a44b85bd45baf6ae639603b4cd6c9e9f2834a7e36a2d5bea36243723d2.jpg){: width="1200" height="800" }
Cells are too large to use the low-power, unlicensed spectrum of Wi-Fi networks. Instead, cellular networks use spectrum licensed for their exclusive use. Because this spectrum is scarce, it is usually awarded by auction. Wireless auctions have generated tens of billions of dollars for the US Treasury since they were first held in 1994.

## What is the cloud?

![Diagram of cloud computing](https://img.mingchen.id.vn/images/c1561648d3b5091936bca17f59c7711911abc74c32cbb7788dadf749f968e753.jpg){: width="1200" height="800" }
Cloud computing describes an approach to computing that became popular in the early 2000s. By storing files on servers and delivering software over the Internet, cloud computing gives users a simpler, more reliable computing experience. Cloud computing lets consumers and businesses treat computing as a utility, leaving the technical details to technology companies.
For example, in the 1990s many people used MS Office to edit documents and spreadsheets. They stored documents on their hard drives, and when a new version of MS Office was released, customers had to buy it and manually install it on their PCs.
Google Docs, by contrast, is a cloud office suite. When users visit docs.google.com, they automatically get the newest version of Google Docs. Because their files are stored on Google's machines, the files are available on every computer. Even better, users never have to worry about losing their files when a hard drive fails (Microsoft now has its own cloud office suite called Office 365).
There are plenty of other examples. Gmail and Hotmail are cloud email services that largely replaced desktop email apps like Outlook. Dropbox is a cloud computing service that automatically syncs data across devices, freeing people from carrying files around on floppy disks. Apple's iCloud automatically copies users' music and other files from the desktop to their mobile devices, sparing users the hassle of syncing over a USB connection.
Cloud computing has also had a big impact on businesses. In the 1990s, companies that wanted to create a website had to buy and operate their own servers. But in 2006, Amazon.com launched Amazon Web Services, letting customers rent servers by the hour. That lowered the barrier to creating a website and made it much easier for sites to scale up capacity quickly as they grew more popular.

## What is a packet?

A packet is the basic unit of information transmitted over the Internet. Splitting information into small, easy-to-digest pieces allows the network's capacity to be used more efficiently.
A packet has two parts. The header holds information that helps the packet reach its destination: the packet's length, its source and destination, and a checksum value that helps the receiver detect whether the packet was damaged in transit. After the header comes the actual data. A packet can hold 64KB of data, equivalent to about 20 pages of plain text.
If Internet routers run into congestion or other technical problems, they are allowed to solve the problem by dropping packets. It is the sending computer's job to notice that a packet never arrived and send another copy. This approach may seem counterintuitive. But it simplifies the Internet's core infrastructure, delivering higher performance at lower cost.

## What is the World Wide Web?

The World Wide Web is a popular way to publish information on the Internet. The web was created by Timothy Berners-Lee, a computer programmer at the European scientific research organization CERN, in 1991. It provided a more powerful and user-friendly interface than other Internet applications. The web supports hyperlinks, letting users browse from one document to another with a single click.
<figure class="post-figure">
<img src="https://img.mingchen.id.vn/images/d73fae09051d7725bfbd2b8892f36aa7aa7e2bc846d15d710cc8b50767e65999.jpg" alt="Tim Berners-Lee, father of the World Wide Web" width="870" height="1200">
<figcaption>Photo: Enrique Dans, CC BY 2.0</figcaption>
</figure>
Over time, the web grew ever more sophisticated, supporting images, audio, video and interactive content. By the mid-1990s, companies like Yahoo and Amazon had started building profitable businesses on the web. In the 2000s, full-featured web-based applications like Yahoo Maps and Google Docs were created.
In 1994, Berners-Lee founded the World Wide Web Consortium (W3C) to serve as the web's official standards body. He remains the W3C's director and continues to oversee the development of web standards. The web is an open platform, however, and the W3C cannot force anyone to accept its proposals. In practice, the organizations with the most influence over the web are Microsoft, Google, Apple and Mozilla, the makers of the leading web browsers. Any technology adopted by these four companies becomes a de facto web standard.
The web has become so popular that many people now treat it as synonymous with the Internet itself. But technically, the web is just one of many Internet applications. Other applications include email and BitTorrent.

## What is a web browser?

A web browser is a computer program that lets users download and view web pages. Browsers are available for desktops, tablets and mobile phones.
![Illustration of the Mosaic browser in 1993](https://img.mingchen.id.vn/images/1a3f2522ea4d1110ced90a21a2432eee357106b7f957c401d57ba74c4df5dafe.jpg){: width="1200" height="800" }
The first widely used browser was Mosaic, created by researchers at the University of Illinois. The Mosaic team moved to California to found Netscape, which built the first commercially successful web browser in 1994.
![Recreation of the Mosaic browser window](https://img.mingchen.id.vn/images/c0127576ca8e08c7c624c45fe1d25c1a8310ae20973daa20fc912a09ac15733a.jpg){: width="1200" height="800" }
![Recreation of the Netscape Navigator browser](https://img.mingchen.id.vn/images/8545bc77227fbea8f5a817d80ce8cd6ac856d79ecf1909e6903da70108608fcb.jpg){: width="1200" height="800" }
Netscape's popularity was soon eclipsed by Microsoft's IE, but an open-source version of the Netscape browser became the modern Firefox browser. Apple released the Safari browser in 2003, and Google released a browser called Chrome in 2008. Chrome went on to dominate: as of late 2026 it holds about two-thirds of worldwide browser usage, followed by Safari at under a fifth, with Edge and Firefox splitting most of the rest (Statcounter, September 2026). Microsoft retired Internet Explorer in June 2022 and points users to Edge (Microsoft, 2022).
![Timeline of web browsers](https://img.mingchen.id.vn/images/c1f79c8fccb1184646565527c1311aff70bb7464021bf4c1dea6c236723ac566.jpg){: width="1200" height="800" }

## What is TLS (and what was SSL)?

TLS stands for Transport Layer Security, the family of encryption technologies that lets web users protect the privacy of the information they transmit over the Internet. "SSL" (Secure Sockets Layer) is simply the old name for the same family: SSL 3.0 was formally deprecated in 2015 after the POODLE attack showed it was fundamentally broken (IETF RFC 7568), and its successor TLS — version 1.3, the latest standard, specified in 2018 (IETF RFC 8446) and revised in 2026 (IETF RFC 9846) — is what actually protects your connection today, even though people still say "SSL" out of habit.
When you visit a secure website such as gmail.com, you see a padlock next to the URL. It indicates that your communication with the site is encrypted. Here is what the interface looks like in Google's Chrome browser.
![Illustration of the HTTPS padlock and an encrypted connection](https://img.mingchen.id.vn/images/7668f221b4e29443a38e81b982d3033ae036ca426f21c2d21de2661764c786fb.jpg){: width="1200" height="800" }

That padlock is supposed to signal that third parties cannot read any information you send or receive. Basically, TLS does this by turning your data into an encrypted message that only the recipient knows how to decode. If a malicious party is listening in on the conversation, it sees only a seemingly random string of characters — not your email content, Facebook posts, credit card numbers or other personal information.
Netscape introduced SSL in 1994; in the early years it was used only on certain kinds of sites, such as online banking websites. In the early 2010s, Google, Yahoo and Facebook all switched their sites and services to encrypted connections, and the push for universal encryption that followed succeeded: today browsers mark plain HTTP sites "Not Secure", and the overwhelming majority of web traffic is encrypted (Google Transparency Report, 2026).

## What is DNS?

DNS — the Domain Name System — is the reason you can reach mingchen by typing mingchen.id.vn into your browser instead of a hard-to-remember numeric address like 216.146.46.10.
The system is hierarchical. For example, .com domains are managed by a company called Verisign. Verisign assigns subdomains like google.com and facebook.com. In turn, the owners of these second-level domains can create subdomains like mail.google.com and maps.google.com.
Because popular websites use domain names to identify themselves publicly, DNS security has become a growing concern. Criminals as well as government spies have tried to compromise DNS to impersonate popular sites like facebook.com and gmail.com and intercept their private communications. A standard called DNSSEC seeks to strengthen DNS security with cryptographic signatures. The plumbing is now largely in place — virtually every top-level domain is signed — but adoption is still a work in progress: about a third of the world's resolvers validate signatures, and only a small single-digit share of individual domains under large TLDs like .com are signed (APNIC Labs, ICANN ITHI, 2025–2026).
![Diagram of the DNS domain name hierarchy](https://img.mingchen.id.vn/images/f66ceb8aec1a9c1ebfa2ba40d7d59d83eb8dfd3072b6f8cca69e28f3df2361ce.jpg){: width="1200" height="800" }

## Who decides which domain names exist and who gets them?

The domain name system is managed by ICANN — a California-based nonprofit. ICANN was founded in 1998. It was granted authority over DNS by the US Department of Commerce, although it has increasingly asserted its independence from the US government.
There are two kinds of domain names. First are generic top-level domains (gTLDs), such as .com, .edu, .org and .gov. Because the Internet originated in the US, these domains tend to be most popular there. Authority over these domains is usually delegated to private organizations.
![Illustration of generic top-level domains](https://img.mingchen.id.vn/images/fd7e1273404789ff23663fe42b14e52ecbd78a14ee6b20c952c5b4774bc81a0b.jpg){: width="1200" height="800" }
Then there are country-code top-level domains (ccTLDs). Every country in the world has its own 2-letter code — the US ccTLD is .us, the UK's is .uk, China's is .cn. These domains are managed by authorities in each country. Some ccTLDs, such as .tv (for the island nation of Tuvalu) and .io (British Indian Ocean Territory), have become popular for use outside their own countries.
![Illustration of country-code top-level domains](https://img.mingchen.id.vn/images/af30f6bf0d7d0b445c1771f3fe94088727e3bb273dbd23bcae747f3383c6f1c1.jpg){: width="1200" height="800" }
In 2011, ICANN voted to make it easier to create new gTLDs. That 2012 application round eventually added more than 1,200 new domains to the Internet's namespace — and the story did not end there: a second application round closed in August 2026 with more than 1,600 applications under review (ICANN, 2026).

## Source

[Vox](https://www.vox.com/2014/6/16/18076282/the-internet)

*Photo credits: the Al Gore photo is the official portrait of the US Vice President (1994, public domain); the Vint Cerf and Bob Kahn photo is a White House photo by Paul Morse (2005, public domain); the Tim Berners-Lee photo is by Enrique Dans ([CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)) — all three via Wikimedia Commons. The remaining diagrams are my own.*

### Sources for the October 2026 refresh (all accessed 22 October 2026)

- [ITU Facts and Figures 2025: Internet use](https://www.itu.int/itu-d/reports/statistics/2025/10/15/ff25-internet-use/) — about 6 billion people online in 2025.
- [FCC Internet Access Services, status as of 30 June 2025](https://www.fcc.gov/document/internet-access-services-status-june-30-2025) — fixed connections by technology (cable 55.2%, fiber 28.5%).
- [Charter completes Time Warner Cable and Bright House transactions, 2016](https://ir.charter.com/news-releases/news-release-details/charter-communications-time-warner-cable-and-bright-house/) — Time Warner Cable absorbed into Charter (Spectrum).
- [AT&T phases out the U-verse brand for Internet and phone, 2016](https://www.nexttv.com/news/att-readies-u-verse-brand-ether-407876); [AT&T stops selling U-verse TV, 2020](https://www.nexttv.com/news/att-stops-selling-u-verse-tv).
- [Statcounter browser market share worldwide, September 2026](https://gs.statcounter.com/browser-market-share) — Chrome about two-thirds, Safari under a fifth.
- [Microsoft: Internet Explorer 11 retired 15 June 2022](https://blogs.windows.com/windowsexperience/2022/06/15/internet-explorer-11-has-retired-and-is-officially-out-of-support-what-you-need-to-know/).
- [IETF RFC 7568: Deprecating SSLv3 (2015)](https://www.rfc-editor.org/info/rfc7568/) and [IETF RFC 8446: TLS 1.3 (2018)](https://www.rfc-editor.org/info/rfc8446/), revised by [IETF RFC 9846: TLS 1.3 (2026)](https://www.rfc-editor.org/info/rfc9846/).
- [Google Transparency Report: HTTPS encryption on the web](https://transparencyreport.google.com/https/overview?hl=en) — about 95% or more of Chrome page loads over HTTPS.
- [Google IPv6 adoption statistics](https://www.google.com/intl/en/ipv6/statistics.html) — about half of Google users on IPv6 in 2026.
- [ICANN: 2026 new-gTLD round closes with 1,616 applications proceeding](https://www.icann.org/en/announcements/details/icann-confirms-number-of-applications-proceeding-in-the-2026-round-22-09-2026-en); [2012 round added 1,200+ gTLDs](https://newgtldprogram.icann.org/en/application-rounds/round2/agb).
- [APNIC Labs DNSSEC validation metrics](https://stats.labs.apnic.net/dnssec/) and [ICANN ITHI Metric M11 (DNSSEC deployment)](https://observatory.research.icann.org/graph-m11.html) — about a third of resolvers validate; single-digit share of domains signed.
