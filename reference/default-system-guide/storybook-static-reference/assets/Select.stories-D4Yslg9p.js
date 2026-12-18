import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{n as t,t as n}from"./Select-DsI90LrI.js";var r,i,a,o,s,c,l,u,d,f,p;function m(){return(m=e((()=>{n(),{expect:r,userEvent:i,within:a}=__STORYBOOK_MODULE_TEST__,o={title:`Components/Select`,component:t,parameters:{layout:`padded`}},s=[{value:`IPL`,label:`IPL`},{value:`IPLFB`,label:`IPLFB`},{value:`OLD`,label:`Old company`,disabled:!0}],c={args:{label:`Company`,options:s,placeholder:`Select a company`,hint:`The company the user works in`},play:async({canvasElement:e})=>{let t=a(e).getByLabelText(`Company`);await i.selectOptions(t,`IPLFB`),await r(t).toHaveValue(`IPLFB`)}},l={args:{label:`Company`,options:s,placeholder:`Select a company`,error:`Pick a company`}},u={args:{label:`Company`,options:s,disabled:!0}},d={args:{label:`Company`,options:[],placeholder:`Loading companies...`,disabled:!0}},f={args:{label:`Company`,options:[],placeholder:`No companies found`}},p=[`Default`,`WithError`,`Disabled`,`Loading`,`Empty`],c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Company',
    options,
    placeholder: 'Select a company',
    hint: 'The company the user works in'
  },
  play: async ({
    canvasElement
  }) => {
    const select = within(canvasElement).getByLabelText('Company');
    await userEvent.selectOptions(select, 'IPLFB');
    await expect(select).toHaveValue('IPLFB');
  }
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Company',
    options,
    placeholder: 'Select a company',
    error: 'Pick a company'
  }
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Company',
    options,
    disabled: true
  }
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Company',
    options: [],
    placeholder: 'Loading companies...',
    disabled: true
  }
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Company',
    options: [],
    placeholder: 'No companies found'
  }
}`,...f.parameters?.docs?.source}}}})))()}m();export{c as Default,u as Disabled,f as Empty,d as Loading,l as WithError,p as __namedExportsOrder,o as default};