import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{n as t,t as n}from"./NoAccess-Cdi6BEsl.js";var r,i,a,o,s,c;function l(){return(l=e((()=>{n(),{expect:r,within:i}=__STORYBOOK_MODULE_TEST__,a={title:`Ams/NoAccess`,component:t,parameters:{layout:`padded`},args:{screen:`User Management`}},o={play:async({canvasElement:e})=>{await r(i(e).getByRole(`alert`)).toHaveTextContent(`You do not have access to User Management.`)}},s={args:{screen:`role details`}},c=[`UserManagement`,`RoleDetails`],o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByRole('alert')).toHaveTextContent('You do not have access to User Management.');
  }
}`,...o.parameters?.docs?.source}}},s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{
  args: {
    screen: 'role details'
  }
}`,...s.parameters?.docs?.source}}}})))()}l();export{s as RoleDetails,o as UserManagement,c as __namedExportsOrder,a as default};