import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{n as t,t as n}from"./ReasonDialog-BSJikHSr.js";var r,i,a,o,s,c,l,u;function d(){return(d=e((()=>{n(),{expect:r,userEvent:i,within:a}=__STORYBOOK_MODULE_TEST__,o={title:`Ams/ReasonDialog`,component:t,parameters:{layout:`padded`}},s={open:!0,title:`Reason for the change`,onConfirm:()=>void 0,onCancel:()=>void 0},c={args:s,play:async()=>{let e=a(document.body).getByRole(`dialog`,{name:`Reason for the change`});await i.click(a(e).getByTestId(`reason-confirm`)),await r(a(e).getByText(`Enter a reason`)).toBeVisible()}},l={args:{...s,busy:!0}},u=[`Open`,`Busy`],c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  args: base,
  play: async () => {
    const dialog = within(document.body).getByRole('dialog', {
      name: 'Reason for the change'
    });
    await userEvent.click(within(dialog).getByTestId('reason-confirm'));
    await expect(within(dialog).getByText('Enter a reason')).toBeVisible();
  }
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  args: {
    ...base,
    busy: true
  }
}`,...l.parameters?.docs?.source}}}})))()}d();export{l as Busy,c as Open,u as __namedExportsOrder,o as default};