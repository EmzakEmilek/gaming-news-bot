// Oslovený človek (typ ja): každé meno má svoju stálu tvár, aby sa postavy medzi videami nemiešali. Sused a susedka sú vždy tí istí.
Object.assign(VLASY,{
 jezko:'M-120 -30L-140 -88L-98 -84L-108 -146L-58 -120L-44 -178L-2 -132L40 -178L56 -120L106 -146L98 -84L140 -88L120 -30Q60 -92 0 -92Q-60 -92 -120 -30Z',
 bocna:'M-122 -8Q-140 -152 -10 -160Q136 -160 122 -8Q112 -62 84 -82Q-20 -68 -66 -112Q-100 -70 -122 -8Z',
 mikado:'M-132 66Q-160 -156 0 -160Q160 -156 132 66L94 66Q110 -48 86 -86Q0 -62 -86 -86Q-110 -48 -94 66Z',
 culik:'M-118 -34Q-126 -146 0 -148Q126 -146 118 -34Q70 -96 0 -96Q-70 -96 -118 -34ZM92 -118Q196 -128 190 44Q184 96 148 104Q164 10 98 -62Z',
 copy:'M-118 -34Q-126 -146 0 -148Q126 -146 118 -34Q70 -100 0 -132Q-70 -100 -118 -34ZM-108 -66Q-196 -62 -190 74Q-168 116 -140 76Q-150 4 -112 -14ZM108 -66Q196 -62 190 74Q168 116 140 76Q150 4 112 -14Z',
 vlny:'M-128 96Q-176 60 -150 10Q-178 -40 -140 -76Q-128 -156 0 -158Q128 -156 140 -76Q178 -40 150 10Q176 60 128 96Q96 90 104 40Q118 -40 60 -92Q-30 -66 -90 -50Q-116 0 -104 40Q-96 90 -128 96Z'});
const TVARE={m:[{v:'bocna',x:'okuliare'},{v:'kucery'},{v:'ofina',x:'brada'},{v:'bocna',x:'sako'},{v:'kratke'},{x:'siltovka'},{v:'jezko'},{v:'ofina'}],
 z:[{v:'mikado'},{v:'culik'},{v:'vlny'},{v:'copy'},{v:'mikado',x:'okuliare'},{v:'culik',x:'okuliare'},{v:'vlny',x:'nahrdelnik'},{v:'drdol',x:'okuliare'}]};
const mojaTvar=(meno,rod)=>meno==='sused'?{v:'jezko',x:'pasik'}:meno==='susedka'?{v:'drdol',x:'nahrdelnik'}:TVARE[rod==='z'?'z':'m'][[...String(meno)].reduce((a,z)=>(a*31+z.codePointAt(0))%997,7)%8];
LUDIA.ja=mojaTvar(TL.meno,(TL.scenar||{}).rod);
