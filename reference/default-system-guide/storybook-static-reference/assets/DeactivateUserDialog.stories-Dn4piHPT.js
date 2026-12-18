import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{D as n,E as r,n as i,t as a}from"./queryClient-CK5G7QNO.js";import{n as o,t as s}from"./DeactivateUserDialog-Cra9uvAV.js";var c,l,u,d,f,p,m,h;function g(){return(g=e((()=>{c=t(),i(),n(),s(),{expect:l,userEvent:u,within:d}=__STORYBOOK_MODULE_TEST__,f={employeeCode:`20001`,name:`Anil Kumar`,email:`anil@example.invalid`,department:`Information Technology`,designation:`Senior Manager`,companies:[],signIn:`SSO`,status:`ACTIVE`,lastSignIn:null,firstSignInAt:null,signInLocked:!1,summaryText:``,activity:[],form:null},p={title:`Users/DeactivateUserDialog`,component:o,parameters:{layout:`padded`},decorators:[e=>(0,c.jsx)(r,{client:new a,children:(0,c.jsx)(e,{})})]},m={args:{user:f,onClose:()=>void 0,onDone:()=>void 0},play:async()=>{let e=d(document.body).getByRole(`dialog`,{name:`Deactivate Anil Kumar`});await u.click(d(e).getByRole(`button`,{name:`Confirm`})),await l(d(e).getByText(`Choose a reason`)).toBeVisible()}},h=[`Open`],m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  args: {
    user,
    onClose: () => undefined,
    onDone: () => undefined
  },
  play: async () => {
    const dialog = within(document.body).getByRole('dialog', {
      name: 'Deactivate Anil Kumar'
    });
    await userEvent.click(within(dialog).getByRole('button', {
      name: 'Confirm'
    }));
    await expect(within(dialog).getByText('Choose a reason')).toBeVisible();
  }
}`,...m.parameters?.docs?.source}}}})))()}g();export{m as Open,h as __namedExportsOrder,p as default};