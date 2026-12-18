import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{i as n,n as r,t as i}from"./ShellSlots-H9S4X5Ie.js";function a(){let{companySwitcher:e}=n();return(0,o.jsx)(`div`,{"data-testid":`slot`,children:e??`empty`})}var o,s,c,l,u,d,f;function p(){return(p=e((()=>{o=t(),i(),{expect:s,within:c}=__STORYBOOK_MODULE_TEST__,l={title:`Layout/ShellSlots`,component:a,parameters:{layout:`padded`}},u={decorators:[e=>(0,o.jsx)(r,{companySwitcher:(0,o.jsx)(`span`,{children:`Company box`}),children:(0,o.jsx)(e,{})})],play:async({canvasElement:e})=>{await s(c(e).getByTestId(`slot`)).toHaveTextContent(`Company box`)}},d={play:async({canvasElement:e})=>{await s(c(e).getByTestId(`slot`)).toHaveTextContent(`empty`)}},f=[`WithCompanyBox`,`WithoutProvider`],u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  decorators: [Story => <ShellSlotsProvider companySwitcher={<span>Company box</span>}>\r
        <Story />\r
      </ShellSlotsProvider>],
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByTestId('slot')).toHaveTextContent('Company box');
  }
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByTestId('slot')).toHaveTextContent('empty');
  }
}`,...d.parameters?.docs?.source}}}})))()}p();export{u as WithCompanyBox,d as WithoutProvider,f as __namedExportsOrder,l as default};