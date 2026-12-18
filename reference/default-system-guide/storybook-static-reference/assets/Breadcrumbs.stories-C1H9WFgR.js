import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{n,t as r}from"./link-DokTIgdx.js";function i({items:e}){return(0,a.jsx)(`nav`,{"aria-label":`Breadcrumb`,"data-testid":`layout-breadcrumbs`,children:(0,a.jsx)(`ol`,{className:`breadcrumb mb-2`,children:e.map((t,r)=>{let i=r===e.length-1;return(0,a.jsx)(`li`,{className:i?`breadcrumb-item active`:`breadcrumb-item`,children:t.href&&!i?(0,a.jsx)(n,{href:t.href,children:t.label}):(0,a.jsx)(`span`,{"aria-current":i?`page`:void 0,children:t.label})},`${t.label}-${r}`)})})})}var a;function o(){return(o=e((()=>{a=t(),r(),i.__docgenInfo={description:`Breadcrumb. In plain words: a nav with an ordered list; the last item marks the current screen.

@epic      EPIC-ADM-01
@story     US-ADM01-012
@subtask   ST-ADM01-012-FE-04
@frd       FR-043.1, FR-043.2, FR-043.3, FR-043.5, FR-042.5, FR-043.4
@workflow  AD-03
@screen    ADM-02
@ac        AC-US012-01
@lld       LLD-EPIC-ADM-01 v0.30 §6.5
@status    built

@returns The rendered breadcrumb`,methods:[],displayName:`Breadcrumbs`,props:{items:{required:!0,tsType:{name:`Array`,elements:[{name:`Crumb`}],raw:`Crumb[]`},description:`The path; the last item is the current screen and is not a link`}}}})))()}function s(){return(s=e((()=>{o()})))()}var c,l,u,d,f,p;function m(){return(m=e((()=>{s(),{expect:c,within:l}=__STORYBOOK_MODULE_TEST__,u={title:`Layout/Breadcrumbs`,component:i,parameters:{layout:`padded`,nextjs:{appDirectory:!0}}},d={args:{items:[{label:`Administration`,href:`/dashboard`},{label:`Role Management`,href:`/users/rolemanagement`},{label:`Edit role`}]},play:async({canvasElement:e})=>{let t=l(e).getByRole(`navigation`,{name:`Breadcrumb`});await c(l(t).getAllByRole(`link`)).toHaveLength(2),await c(l(t).getByText(`Edit role`)).toHaveAttribute(`aria-current`,`page`)}},f={args:{items:[{label:`Administration`}]}},p=[`ThreeSteps`,`OneStep`],d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  args: {
    items: [{
      label: 'Administration',
      href: '/dashboard'
    }, {
      label: 'Role Management',
      href: '/users/rolemanagement'
    }, {
      label: 'Edit role'
    }]
  },
  play: async ({
    canvasElement
  }) => {
    const nav = within(canvasElement).getByRole('navigation', {
      name: 'Breadcrumb'
    });
    await expect(within(nav).getAllByRole('link')).toHaveLength(2);
    await expect(within(nav).getByText('Edit role')).toHaveAttribute('aria-current', 'page');
  }
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  args: {
    items: [{
      label: 'Administration'
    }]
  }
}`,...f.parameters?.docs?.source}}}})))()}m();export{f as OneStep,d as ThreeSteps,p as __namedExportsOrder,u as default};